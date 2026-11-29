// Builds the ONE Word news template (.dotx) and one sample Word story (.docx) with an embedded picture.
// Usage: node make_news_word.js <repo-root>
const fs = require("fs"), path = require("path");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle, ImageRun, AlignmentType } = require("docx");
const ROOT = process.argv[2] || ".";

const FONT = "Arial", INK = "17262E", MUTED = "5C6E77", ACCENT = "0B5563";
const styles = {
  default: { document: { run: { font: FONT, size: 22, color: INK }, paragraph: { spacing: { after: 160, line: 300, lineRule: "auto" } } } },
  paragraphStyles: [
    { id: "NewsHeadline", name: "News Headline", basedOn: "Normal", next: "NewsStandfirst", quickFormat: true,
      run: { font: FONT, size: 48, bold: true, color: INK }, paragraph: { spacing: { before: 360, after: 120, line: 264, lineRule: "auto" }, keepNext: true, outlineLevel: 0 } },
    { id: "NewsStandfirst", name: "News Standfirst", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 28, color: MUTED }, paragraph: { spacing: { before: 0, after: 240, line: 300, lineRule: "auto" }, keepNext: true } },
    { id: "NewsQuote", name: "News Quote", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 26, italics: true, color: ACCENT }, paragraph: { spacing: { before: 200, after: 200 }, indent: { left: 567 }, border: { left: { style: BorderStyle.SINGLE, size: 24, color: ACCENT, space: 12 } } } },
    { id: "Caption", name: "Caption", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 18, color: MUTED }, paragraph: { spacing: { before: 60, after: 240 } } },
    { id: "NewsKicker", name: "News Kicker", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 18, bold: true, color: ACCENT, characterSpacing: 40 }, paragraph: { spacing: { after: 120 } } },
    { id: "NewsInstruction", name: "News Instruction", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 18, italics: true, color: "8A5A00" }, paragraph: { spacing: { before: 0, after: 80 }, shading: { type: ShadingType.CLEAR, fill: "FFF6DD", color: "auto" } } },
  ],
};
const page = { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1247, right: 1247 } } }; // A4, 2.2 cm sides
const TW = 11906 - 1247 * 2, C1 = 2400, C2 = TW - C1;
const border = { style: BorderStyle.SINGLE, size: 4, color: "C9D3D8" };
const cell = (text, w, label) => new TableCell({ width: { size: w, type: WidthType.DXA }, borders: { top: border, bottom: border, left: border, right: border },
  shading: label ? { type: ShadingType.CLEAR, fill: "E8F1F3", color: "auto" } : undefined, margins: { top: 60, bottom: 60, left: 120, right: 120 },
  children: [new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text, bold: !!label, size: 20, color: label ? ACCENT : INK })] })] });
const card = (rows) => new Table({ width: { size: TW, type: WidthType.DXA }, columnWidths: [C1, C2], rows: rows.map(([k, v]) => new TableRow({ children: [cell(k, C1, true), cell(v, C2)] })) });
const P = (text, style) => new Paragraph({ style, children: [new TextRun(text)] });
const I = (text) => P(text, "NewsInstruction");
const kicker = new Paragraph({ style: "NewsKicker", children: [new TextRun("ACE NEWS")] });

// ---------- the template ----------
const tpl = new Document({ creator: "Cynmark Systems Limited", title: "ONE News Story Template", styles, sections: [{ properties: page, children: [
  kicker,
  I("How to use this template. Fill in the right-hand column of the story card. Write the headline, the standfirst and the story in the styled paragraphs below. Paste pictures straight into the document and put a Caption line under each one. Delete these yellow lines before you save."),
  I("Save the story in company/news/ as YYYY-MM-DD-short-name.docx, for example 2026-12-01-new-crew-boat.docx. The pictures travel inside the Word file: there is nothing else to upload."),
  card([["Date", "2026-12-01"], ["Importance", "2"], ["Keywords", "keyword one, keyword two"], ["Site", "PAP"], ["Element", "6"], ["Links", "KPI:SCE-DONE, DOC:ACE-AIM-STD-001"], ["Author", "Full Name — Job Title"], ["Expires", ""]]),
  I("Importance: 1 = lead story, 2 = feature, 3 = brief. Site: PAP, CHB, SAP, CPF, LND, PLB or HOF, or leave blank. Element: 1 to 10, or leave blank. Links: KPI:, DOC:, PRS:, EV:, CI:, RISK: or PERSON: followed by the ID, separated by commas."),
  P("Write the headline here", "NewsHeadline"),
  P("One sentence that tells staff why this matters.", "NewsStandfirst"),
  I("Paste the main picture here (landscape, at least 1200 pixels wide). The first picture is used as the story's lead picture."),
  P("Caption: what the picture shows.", "Caption"),
  P("Write the story in short paragraphs, in the Normal style. Say what happened, who did it and what changes for staff."),
  P("A second paragraph if you need one. Keep the whole story under about 300 words."),
  P("A quote, if you have one. — Full Name, Job Title", "NewsQuote"),
] }] });

// ---------- a sample Word story ----------
const pic = fs.readFileSync(path.join(ROOT, "notes/ONE_Session5_Pack/art/crane-lift.png"));
const story = new Document({ creator: "Christina Bain", title: "Stop work: the crane lift that waited", styles, sections: [{ properties: page, children: [
  kicker,
  card([["Date", "2026-11-16"], ["Importance", "2"], ["Keywords", "stop work, lifting, shore base, safety"], ["Site", "PLB"], ["Element", "8"], ["Links", "KPI:STOP-WORK, KPI:PTW-NC"], ["Author", "Christina Bain — HSE Manager"], ["Expires", ""]]),
  P("Stop work: the crane lift that waited", "NewsHeadline"),
  P("A rigger at Point Lisas stopped a lift when the wind picked up. Nobody argued, and the lift went ahead safely an hour later.", "NewsStandfirst"),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [new ImageRun({ type: "png", data: pic, transformation: { width: 600, height: 338 }, altText: { title: "Crane lift", description: "A rigger holds up a stop sign beside a container on the quay", name: "crane-lift" } })] }),
  P("The quay at the Point Lisas Shore Base.", "Caption"),
  P("Halfway through loading the supply boat, the wind across the quay rose above the crane's limit for the container on the hook. The rigger called a stop. The crane operator set the load down, the supervisor agreed, and the crew waited for the squall to pass."),
  P("That is exactly how stop work is meant to work: anyone can call it, nobody is blamed for it, and the job carries on when it is safe. Crews recorded 11 stop-work interventions across ACE in October, the most this year."),
  P("Calling a stop is never wasted time. It is the cheapest barrier we have. — Christina Bain, HSE Manager", "NewsQuote"),
] }] });

(async () => {
  const tdir = path.join(ROOT, "standards/templates"); fs.mkdirSync(tdir, { recursive: true });
  // a .dotx is a .docx whose main part has the template content type
  const JSZip = require("jszip");
  const tbuf = await Packer.toBuffer(tpl); const z = await JSZip.loadAsync(tbuf);
  const ct = (await z.file("[Content_Types].xml").async("string")).replace("application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml");
  z.file("[Content_Types].xml", ct);
  fs.writeFileSync(path.join(tdir, "ONE_News_Template.dotx"), await z.generateAsync({ type: "nodebuffer", compression: "DEFLATE" }));
  fs.writeFileSync(path.join(ROOT, "notes/ONE_Session5_Pack/art/ONE_News_Template_preview.docx"), tbuf);
  fs.writeFileSync(path.join(ROOT, "company/news/2026-11-16-stop-work-crane.docx"), await Packer.toBuffer(story));
  console.log("Written: standards/templates/ONE_News_Template.dotx, company/news/2026-11-16-stop-work-crane.docx (1 picture inside)");
})();
