import assert from "node:assert/strict";
import { test } from "node:test";
import {
  degrees,
  PDFArray,
  PDFDict,
  PDFDocument,
  PDFName,
  PDFRawStream,
  type PDFRef,
} from "@cantoo/pdf-lib";
import { withoutPictures } from "../app/plans/shrink.ts";

const name = PDFName.of;

/** One turned page with words, a large picture, a hidden layer and data of a drawing program. */
async function plan(): Promise<{ pdf: PDFDocument; bytes: ArrayBuffer }> {
  const pdf = await PDFDocument.create();
  const { context, catalog } = pdf;
  const page = pdf.addPage([792, 612]);
  page.setRotation(degrees(90));
  page.drawText("Rear setback 7 ft", { x: 60, y: 500 });
  const pixels = new Uint8Array(1000 * 1000).map((_, index) => (index * 7919) % 251);
  const picture = context.stream(pixels, {
    Type: "XObject", Subtype: "Image", Width: 1000, Height: 1000,
    ColorSpace: "DeviceGray", BitsPerComponent: 8,
  });
  page.node.setXObject(name("Photo"), context.register(picture));
  const copy = context.register(context.stream(new Uint8Array(500_000), {}));
  page.node.set(name("PieceInfo"), context.obj({ Program: { Private: copy } }));
  const layer = context.register(context.obj({ Type: "OCG", Name: "Hidden" }));
  catalog.set(name("OCProperties"), context.obj({ OCGs: [layer], D: { OFF: [layer] } }));
  return { pdf, bytes: new Uint8Array(await pdf.save({ useObjectStreams: false })).buffer };
}

const contentsOf = (pdf: PDFDocument) => {
  const { node } = pdf.getPage(0);
  const contents = node.Contents();
  const streams = contents instanceof PDFArray ? contents.asArray() : [contents];
  return streams.map((one) => {
    const stream = pdf.context.lookup(one);
    assert.ok(stream instanceof PDFRawStream);
    return Buffer.from(stream.contents).toString("base64");
  });
};

test("pictures and unused data go, and the page stays the same", async () => {
  const { bytes } = await plan();
  assert.ok(bytes.byteLength > 1_400_000);
  const small = await withoutPictures(bytes);
  assert.ok(small.length < 5_000, `${small.length} bytes`);

  const before = await PDFDocument.load(bytes);
  const after = await PDFDocument.load(small);
  assert.deepEqual(contentsOf(after), contentsOf(before));
  const page = after.getPage(0);
  assert.equal(page.getRotation().angle, 90);
  assert.deepEqual(page.getSize(), { width: 792, height: 612 });
  assert.ok(after.catalog.lookup(name("OCProperties"), PDFDict).has(name("D")));

  // Still a picture on the page, so that the server can recognise a scan.
  const pictures = page.node.Resources()?.lookup(name("XObject"), PDFDict);
  const dot = after.context.lookup(pictures?.get(name("Photo")) as PDFRef);
  assert.ok(dot instanceof PDFRawStream);
  assert.equal(String(dot.dict.get(name("Subtype"))), "/Image");
  assert.equal(String(dot.dict.get(name("Width"))), "1");
  assert.ok(dot.dict.has(name("SMask")));
});

test("a damaged or locked file is refused", async () => {
  const { pdf, bytes } = await plan();
  await assert.rejects(withoutPictures(new TextEncoder().encode("%PDF-1.7 nothing").buffer));
  await assert.rejects(withoutPictures(bytes.slice(0, 300)));
  pdf.encrypt({ userPassword: "test", ownerPassword: "test" });
  await assert.rejects(withoutPictures(new Uint8Array(await pdf.save()).buffer));
});
