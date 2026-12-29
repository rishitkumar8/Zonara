import {
  PDFArray,
  PDFDict,
  PDFDocument,
  type PDFObject,
  PDFName,
  PDFRawStream,
  PDFRef,
  PDFStream,
} from "@cantoo/pdf-lib";

// None of these holds words or lines of a page. Drawing programs can keep a second copy of the plan
// in PieceInfo, and it can be larger than the pages.
const NOT_NEEDED = ["PieceInfo", "Metadata", "Thumb", "StructTreeRoot", "EmbeddedFiles", "AF"];

/**
 * A copy of the PDF without its pictures, which Zonara cannot read anyway.
 *
 * Each picture becomes one transparent dot of the same size on the page. So the words, the lines and
 * their places stay, and the server can still tell which pages are scans.
 */
export async function withoutPictures(data: ArrayBuffer): Promise<Uint8Array<ArrayBuffer>> {
  const pdf = await PDFDocument.load(data, { updateMetadata: false, throwOnInvalidObject: true });
  if (pdf.getPageCount() === 0) throw new Error("The end of this PDF is missing.");
  const { context } = pdf;
  const dot = {
    Type: "XObject",
    Subtype: "Image",
    Width: 1,
    Height: 1,
    ColorSpace: "DeviceGray",
    BitsPerComponent: 8,
  };
  const transparent = context.register(context.stream(new Uint8Array([0]), dot));
  const picture = context.stream(new Uint8Array([255]), { ...dot, SMask: transparent });

  for (const [ref, object] of context.enumerateIndirectObjects()) {
    if (ref === transparent) continue;
    if (isPicture(object)) context.assign(ref, picture);
    else if (object instanceof PDFDict) {
      for (const name of NOT_NEEDED) object.delete(PDFName.of(name));
    }
  }
  removeUnused(pdf);
  return new Uint8Array(await pdf.save({ updateFieldAppearances: false }));
}

function isPicture(object: PDFObject): boolean {
  return (
    object instanceof PDFRawStream &&
    object.dict.lookup(PDFName.of("Subtype")) === PDFName.of("Image")
  );
}

/** Leave out everything that no page refers to any more. */
function removeUnused({ context }: PDFDocument): void {
  const used = new Set<PDFRef>();
  // A list instead of recursion, because a chain in a bad file can be very long.
  const open: (PDFObject | undefined)[] = [context.trailerInfo.Root, context.trailerInfo.Info];
  while (open.length > 0) {
    const object = open.pop();
    if (object instanceof PDFRef) {
      if (used.has(object)) continue;
      used.add(object);
      open.push(context.lookup(object));
    } else if (object instanceof PDFArray) open.push(...object.asArray());
    else if (object instanceof PDFDict) open.push(...object.values());
    else if (object instanceof PDFStream) open.push(object.dict);
  }
  for (const [ref] of context.enumerateIndirectObjects()) {
    if (!used.has(ref)) context.delete(ref);
  }
}
