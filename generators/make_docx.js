#!/usr/bin/env node
// Generic CV + cover-letter docx generator for application packets.
// Usage: node generators/make_docx.js "applications/<Company>" "<CV filename base>" "<Letter filename base>"
// Example:
//   node generators/make_docx.js "applications/Acme" \
//     "Jane Smith - Account Manager - Acme" \
//     "Jane Smith - Cover Letter - Acme"
// Reads cv.md and cover-letter.md from the folder. cv.md format (the standard
// packet format): line1 name, line2 contact, "Professional Summary" para,
// "Work Experience" with [company line / "Title | Dates" line / "- bullet"...],
// "Education" (same shape, entries may lack dates), "Skills" with "Label - text".

const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, LevelFormat,
  BorderStyle, PositionalTab, PositionalTabAlignment, PositionalTabRelativeTo,
  PositionalTabLeader,
} = require("docx");

const [, , folder, cvName, letterName] = process.argv;
if (!folder || !cvName || !letterName) {
  console.error("Usage: node make_docx.js <folder> <cv filename base> <letter filename base>");
  process.exit(1);
}
const root = path.resolve(__dirname, "..");
const dir = path.resolve(root, folder);
const cvText = fs.readFileSync(path.join(dir, "cv.md"), "utf8");
const letterText = fs.readFileSync(path.join(dir, "cover-letter.md"), "utf8");

// ---------- building blocks ----------
const nameLine = cvText.split("\n")[0].trim();
const contactLine = cvText.split("\n")[1].trim();
function nameBlock() {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
    children: [new TextRun({ text: nameLine, bold: true, size: 34 })] });
}
function contactBlock() {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
    children: [new TextRun({ text: contactLine.replace(/ \| /g, "  |  "), size: 19 })] });
}
function heading(text) {
  return new Paragraph({ spacing: { before: 240, after: 90 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "888888", space: 2 } },
    children: [new TextRun({ text, bold: true, size: 22, allCaps: true })] });
}
function para(text, after = 80) {
  return new Paragraph({ spacing: { after }, children: [new TextRun({ text, size: 21 })] });
}
function bullet(text) {
  return new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 50 },
    children: [new TextRun({ text, size: 21 })] });
}
function company(name) {
  return new Paragraph({ spacing: { before: 150, after: 20 },
    children: [new TextRun({ text: name, bold: true, size: 22 })] });
}
function titleDates(title, dates) {
  const runs = [new TextRun({ text: title, italics: true, size: 21 })];
  if (dates) {
    runs.push(new TextRun({ children: [new PositionalTab({
      alignment: PositionalTabAlignment.RIGHT,
      relativeTo: PositionalTabRelativeTo.MARGIN,
      leader: PositionalTabLeader.NONE })] }));
    runs.push(new TextRun({ text: dates, size: 21 }));
  }
  return new Paragraph({ spacing: { after: 40 }, children: runs });
}
function skill(label, rest) {
  return new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 50 },
    children: [new TextRun({ text: label + " ", bold: true, size: 21 }),
      new TextRun({ text: rest, size: 21 })] });
}

// ---------- parse cv.md ----------
const lines = cvText.split("\n");
function idxOf(h) { const i = lines.findIndex(l => l.trim() === h); if (i < 0) throw new Error("missing section: " + h); return i; }
const iSum = idxOf("Professional Summary");
const iExp = idxOf("Work Experience");
const iEdu = idxOf("Education");
const iSk = idxOf("Skills");

const summary = lines.slice(iSum + 1, iExp).map(l => l.trim()).filter(Boolean).join(" ");

function parseEntries(start, end) {
  const out = [];
  let k = start;
  while (k < end) {
    const L = lines[k].trim();
    if (!L) { k++; continue; }
    if (L.startsWith("- ")) { out.push({ bullet: L.slice(2) }); k++; continue; }
    // company line; next non-empty is title (maybe "Title | Dates", maybe plain)
    const comp = L;
    let k2 = k + 1;
    while (k2 < end && !lines[k2].trim()) k2++;
    const tl = (lines[k2] || "").trim();
    if (tl.startsWith("- ")) { out.push({ company: comp }); k = k2; continue; }
    if (tl.includes(" | ")) {
      const parts = tl.split(" | ");
      const dates = parts.pop();
      out.push({ company: comp, title: parts.join(" | "), dates });
    } else {
      out.push({ company: comp, title: tl, dates: "" });
    }
    k = k2 + 1;
  }
  return out;
}

const cvChildren = [nameBlock(), contactBlock(), heading("Professional Summary"), para(summary, 60), heading("Work Experience")];
for (const e of parseEntries(iExp + 1, iEdu)) {
  if (e.bullet) cvChildren.push(bullet(e.bullet));
  else { cvChildren.push(company(e.company)); if (e.title) cvChildren.push(e.dates ? titleDates(e.title, e.dates) : para(e.title, 40)); }
}
cvChildren.push(heading("Education"));
for (const e of parseEntries(iEdu + 1, iSk)) {
  if (e.bullet) cvChildren.push(bullet(e.bullet));
  else { cvChildren.push(company(e.company)); if (e.title) cvChildren.push(e.dates ? titleDates(e.title, e.dates) : para(e.title, 40)); }
}
cvChildren.push(heading("Skills"));
for (const L of lines.slice(iSk + 1)) {
  const t = L.trim();
  if (!t) continue;
  const m = t.split(" - ");
  cvChildren.push(skill(m[0] + " -", m.slice(1).join(" - ")));
}

// ---------- parse cover-letter.md ----------
const paras = letterText.split(/\n\s*\n/).map(p => p.replace(/\n/g, " ").trim()).filter(Boolean);
const letterChildren = [nameBlock(), contactBlock()];
for (const p of paras) {
  if (p === nameLine || p === "Regards,") { letterChildren.push(para(p, 20)); continue; }
  if (p.startsWith("Regards,")) {
    letterChildren.push(para("Regards,", 20));
    letterChildren.push(para(p.replace("Regards,", "").trim()));
    continue;
  }
  letterChildren.push(para(p, 160));
}

// ---------- build ----------
function makeDoc(children) {
  return new Document({
    styles: { default: { document: { run: { font: "Calibri", size: 22 } } } },
    numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET,
      text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 340, hanging: 170 } } } }] }] },
    sections: [{ properties: { page: { margin: { top: 850, bottom: 850, left: 900, right: 900 } } }, children }],
  });
}

(async () => {
  for (const [file, children] of [[cvName, cvChildren], [letterName, letterChildren]]) {
    const buf = await Packer.toBuffer(makeDoc(children));
    fs.writeFileSync(path.join(dir, file + ".docx"), buf);
    console.log("wrote:", file + ".docx");
  }
})();
