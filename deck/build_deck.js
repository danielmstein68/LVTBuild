// Builds deck/twin_cities_lvtbuild.pptx from deck/data.json (written by make_data.py).
// Every number on a slide comes from data.json or is quoted from a named file in the
// speaker notes.   node deck/build_deck.js   (from the repo root)

const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const SKILL = process.env.PPTX_SKILL_DIR;
const D = JSON.parse(fs.readFileSync(path.join(__dirname, "data.json"), "utf8"));
const M = D.cities.minneapolis, S = D.cities.st_paul;
const A = (f) => path.join(__dirname, "assets", f);

const THEME = {
  name: "CLE",
  headFontFace: "Arial",
  bodyFontFace: "Arial",
  colors: {
    dk1: "1A1A1A", lt1: "FFFFFF", dk2: "352977", lt2: "EAE7E8",
    accent1: "352977", accent2: "8A80B5", accent3: "B7E3E0", accent4: "6B6B6B",
    accent5: "C9C4DD", accent6: "1F1747", hlink: "352977", folHlink: "6B5FA8",
  },
};
const PURPLE = "352977", MID = "8A80B5", LIGHT = "C9C4DD", GRAY = "EAE7E8", INK = "1A1A1A",
  MUTED = "6B6B6B", TEAL = "B7E3E0";

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "What a land value tax would build in Minneapolis and St. Paul";
pres.company = "Center for Land Economics";
const C = pres.SchemeColor;

const fmt = (n) => Math.round(n).toLocaleString("en-US");
const W = 13.333;

// ---------- layouts ----------
pres.defineSlideMaster({
  title: "COVER",
  background: { color: PURPLE },
  objects: [
    { image: { path: A("CLE-logo_white.png"), x: 0.8, y: 6.35, w: 2.6, h: 0.443 } },
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.0, w: 11.2, h: 2.2,
        fontSize: 44, bold: true, color: "FFFFFF", valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 4.45, w: 11.2, h: 0.8,
        fontSize: 18, color: "DCD8EC", valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: "FFFFFF" },
  margin: [0.4, 0.6, 0.6, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 1.05,
        fontSize: 28, bold: true, color: PURPLE, valign: "top", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "source", type: "body", x: 0.6, y: 6.62, w: 12.1, h: 0.3,
        fontSize: 10, color: MUTED, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: "LVTBuild · Minneapolis and St. Paul · Internal draft, December 2026",
        options: { x: 0.6, y: 7.0, w: 8, h: 0.28, fontSize: 9, color: "9A9A9A", margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.28, fontSize: 9, color: "9A9A9A", align: "right" },
});
pres.defineSlideMaster({
  title: "CLOSING",
  background: { color: PURPLE },
  objects: [
    { image: { path: A("CLE-logo_white.png"), x: 0.8, y: 6.55, w: 2.2, h: 0.375 } },
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 0.5, w: 11.7, h: 1.0,
        fontSize: 30, bold: true, color: "FFFFFF", valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.28, fontSize: 9, color: "C9C4DD", align: "right" },
});

let section = null;
function slide(title, source, sectionTitle, notes) {
  if (sectionTitle !== section) { pres.addSection({ title: sectionTitle }); section = sectionTitle; }
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle });
  s.addText(title, { placeholder: "title" });
  if (source) s.addText(source, { placeholder: "source" });
  if (notes) s.addNotes(notes);
  return s;
}
function text(s, t, o) { s.addText(t, Object.assign({ isTextBox: true, fontSize: 14, color: INK, margin: 0, valign: "top" }, o)); }
function card(s, x, y, w, h, fill, name) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, fill: { color: fill }, line: { color: fill },
    rectRadius: 0.08, objectName: name });
}
const AX = { catAxisLabelColor: "4A4A4A", valAxisLabelColor: "4A4A4A", catAxisLabelFontFace: "+mn-lt",
  valAxisLabelFontFace: "+mn-lt", catAxisLabelFontSize: 12, valAxisLabelFontSize: 11,
  dataLabelFontFace: "+mn-lt", dataLabelFontSize: 12, dataLabelColor: INK,
  valGridLine: { color: "E2E0E6", size: 0.5 }, catGridLine: { style: "none" },
  legendFontFace: "+mn-lt", legendFontSize: 12, legendColor: "4A4A4A" };
const chartOpts = (o) => Object.assign({}, AX, o);

// ---------- 1. cover ----------
pres.addSection({ title: "Opening" }); section = "Opening";
{
  const s = pres.addSlide({ masterName: "COVER", sectionTitle: "Opening" });
  s.addText("What a land value tax would build in Minneapolis and St. Paul", { placeholder: "title" });
  s.addText("LVTBuild results · Internal draft · December 2026", { placeholder: "body" });
  s.addNotes("Internal walkthrough of LVTBuild's Twin Cities results: capacity, feasibility, the effect of the tax shift, and how far to trust it. All numbers from the committed model (lvtbuild main, commit 1e24fd7 and the report fix after it).");
}

// ---------- 2. bottom line ----------
{
  const s = slide(`The tax shift adds about ${fmt(M.units_per_year)} homes a year in Minneapolis and ${fmt(S.units_per_year)} in St. Paul`,
    "Source: LVTBuild city runs, cities/minneapolis and cities/st_paul outputs/summary.md. Cost channel only; net of homes replaced.",
    "Opening",
    `Normal market: the curve is set to each city's ten-year pace of market-rate building (${fmt(M.ten_year_pace)} and ${fmt(S.ten_year_pace)} units a year in the zones the model covers). Today's market: the same curve set to the 2024-25 pace (${fmt(M.recent_pace)} and ${fmt(S.recent_pace)} a year). Ranges: hard costs +/-15% and the conversion slope +/-1 standard error. The two estimates are reported side by side and never blended.`);
  const cols = [[M, 0.6], [S, 6.85]];
  for (const [c, x] of cols) {
    card(s, x, 1.65, 5.9, 2.55, PURPLE, `${c.name} normal market`);
    text(s, c.name, { x: x + 0.35, y: 1.85, w: 5.2, h: 0.4, fontSize: 18, bold: true, color: "FFFFFF" });
    text(s, `+${fmt(c.units_per_year)}`, { x: x + 0.35, y: 2.3, w: 3.2, h: 1.1, fontSize: 66, bold: true, color: "FFFFFF" });
    text(s, `homes a year in a normal market\nrange ${fmt(c.range[0])}–${fmt(c.range[1])}`,
      { x: x + 0.35, y: 3.4, w: 5.2, h: 0.65, fontSize: 14, color: "DCD8EC" });
    card(s, x, 4.4, 5.9, 1.75, GRAY, `${c.name} today's market`);
    text(s, `+${fmt(c.todays_market)}`, { x: x + 0.35, y: 4.6, w: 1.9, h: 0.9, fontSize: 48, bold: true, color: PURPLE });
    text(s, `a year at today's slow market\nrange ${fmt(c.todays_market_range[0])}–${fmt(c.todays_market_range[1])}`,
      { x: x + 2.3, y: 4.75, w: 3.4, h: 0.75, fontSize: 14, color: INK });
  }
}

// ---------- 3. three questions ----------
{
  const s = slide("LVTBuild answers three questions for each city", "LVTBuild is the companion to LVTShift, which models who pays more and who pays less.",
    "Opening",
    "Capacity: zoning limits and building prototypes on every parcel. Feasibility: a pro forma for the best project on each parcel, at today's rents and costs. Change: how the tax shift moves each parcel's chance of being built. Two channels are reported separately and never combined: the cost channel (this deck's unit estimate) and the land release channel (holding costs on idle land, described on slide 15).");
  const items = [
    ["Capacity", "How much more housing does zoning allow?", `${fmt(M.additional_capacity)} more homes in Minneapolis, ${fmt(S.additional_capacity)} in St. Paul`],
    ["Feasibility", "How much of it pencils today?", `${fmt(M.feasible_today)} and ${fmt(S.feasible_today)} units clear the bar`],
    ["Change", "How much more gets built under the tax shift?", `+${fmt(M.units_per_year)} and +${fmt(S.units_per_year)} homes a year`],
  ];
  items.forEach(([h, q, a], i) => {
    const x = 0.6 + i * 4.1;
    card(s, x, 1.75, 3.8, 4.4, GRAY, `question ${i + 1}`);
    s.addShape(pres.shapes.OVAL, { x: x + 0.35, y: 2.05, w: 0.8, h: 0.8, fill: { color: PURPLE }, line: { color: PURPLE } });
    text(s, String(i + 1), { x: x + 0.35, y: 2.05, w: 0.8, h: 0.8, fontSize: 26, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
    text(s, h, { x: x + 0.35, y: 3.1, w: 3.2, h: 0.5, fontSize: 22, bold: true, color: PURPLE });
    text(s, q, { x: x + 0.35, y: 3.65, w: 3.2, h: 0.9, fontSize: 16, color: INK });
    text(s, a, { x: x + 0.35, y: 4.75, w: 3.2, h: 1.1, fontSize: 14, color: MUTED });
  });
}

// ---------- 4. capacity ----------
{
  const s = slide("Zoning already allows hundreds of thousands more homes",
    "Additional capacity = most units any model building fits within zoning, less homes there today, on developable parcels. Small homes: Minneapolis lots that allow up to three homes but can't take an apartment building.",
    "Capacity",
    `Apartment-zone capacity: Minneapolis ${fmt(M.additional_capacity)}, St. Paul ${fmt(S.additional_capacity)}. Small homes: Minneapolis ${fmt(M.small_homes)} on ${fmt(M.small_home_lots)} lots (UN and RM districts, Minneapolis code 545.990 and Table 545-1). St. Paul's H1/H2 districts are sized with the apartment prototypes, so there is no separate small-home count there. Parcels left out: condos, exempt, subsidized, recent construction (summary.md).`);
  s.addChart(pres.charts.BAR, [
    { name: "Apartment buildings", labels: ["Minneapolis", "St. Paul"], values: [M.additional_capacity, S.additional_capacity] },
    { name: "Up to three homes a lot", labels: ["Minneapolis", "St. Paul"], values: [M.small_homes, 0] },
  ], chartOpts({ x: 0.6, y: 1.55, w: 8.2, h: 4.9, barDir: "bar", barGrouping: "stacked", chartColors: [PURPLE, MID],
    showValue: true, dataLabelPosition: "ctr", dataLabelColor: "FFFFFF", dataLabelFormatCode: "#,##0;;;",
    valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "b", catAxisOrientation: "maxMin", barGapWidthPct: 60 }));
  card(s, 9.2, 1.75, 3.5, 4.5, GRAY, "capacity takeaway");
  text(s, `${fmt(M.additional_capacity + M.small_homes)}`, { x: 9.5, y: 2.05, w: 3.0, h: 0.8, fontSize: 36, bold: true, color: PURPLE });
  text(s, "more homes allowed in Minneapolis", { x: 9.5, y: 2.85, w: 3.0, h: 0.7, fontSize: 14 });
  text(s, `${fmt(S.additional_capacity)}`, { x: 9.5, y: 3.85, w: 3.0, h: 0.8, fontSize: 36, bold: true, color: PURPLE });
  text(s, "more homes allowed in St. Paul", { x: 9.5, y: 4.65, w: 3.0, h: 0.7, fontSize: 14 });
}

// ---------- 5. funnel ----------
{
  const s = slide("Only a fraction pencils today, and the reform makes tens of thousands more units feasible",
    "Units net of homes replaced, base costs. Feasible: the parcel's best project clears a return on cost of cap rate + 1 point (5.75%).",
    "Capacity",
    `Minneapolis: ${fmt(M.on_candidates)} units of capacity on underbuilt parcels, ${fmt(M.feasible_today)} feasible today, ${fmt(M.newly_feasible)} newly feasible under the reform. St. Paul: ${fmt(S.on_candidates)}, ${fmt(S.feasible_today)}, ${fmt(S.newly_feasible)}. Newly feasible is a stock, not a yearly flow: the yearly estimate comes from the conversion curve.`);
  s.addChart(pres.charts.BAR, [
    { name: "Minneapolis", labels: ["Capacity on underbuilt parcels", "Feasible today", "Newly feasible under the reform"], values: [M.on_candidates, M.feasible_today, M.newly_feasible] },
    { name: "St. Paul", labels: ["Capacity on underbuilt parcels", "Feasible today", "Newly feasible under the reform"], values: [S.on_candidates, S.feasible_today, S.newly_feasible] },
  ], chartOpts({ x: 0.6, y: 1.55, w: 12.1, h: 4.95, barDir: "col", barGrouping: "clustered", chartColors: [PURPLE, MID],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0",
    showLegend: true, legendPos: "t", barGapWidthPct: 70, catAxisLabelFontSize: 13 }));
}

// ---------- 6. pro forma ----------
{
  const s = slide("A project gets built when it earns more than its cost of capital",
    `Cap rate ${(M.cap_rate * 100).toFixed(2)}% (Northmarq Q2 2026, Class A low end) + 1 point. Fees: Met Council SAC + city park dedication. Taxes at the full rate on a new apartment building.`,
    "Feasibility",
    "Each candidate parcel is tested with five building prototypes (2-story low-rise to 12-story concrete) within its zoning envelope; the best return on cost wins. Acquisition is land plus any existing building plus demolition. Rents stay at today's market level in both runs. Single-stair buildings (up to 3 stories, 4 units a story) get the extra floor area the Minnesota rule allows.");
  const boxes = [
    ["Rent", "Zillow rent by ZIP code, scaled to recent projects"],
    ["Less operating costs and property tax", "27% of income for operations; full tax bill"],
    ["Net income", "per year, once leased up"],
    ["Divided by development cost", "land and old building + hard costs + 35% soft costs + fees"],
  ];
  boxes.forEach(([h, d], i) => {
    const x = 0.6 + i * 3.08;
    card(s, x, 1.85, 2.78, 2.35, i === 2 ? PURPLE : GRAY, `step ${i + 1}`);
    text(s, h, { x: x + 0.25, y: 2.05, w: 2.3, h: 0.95, fontSize: 17, bold: true, color: i === 2 ? "FFFFFF" : PURPLE });
    text(s, d, { x: x + 0.25, y: 3.05, w: 2.3, h: 1.0, fontSize: 13, color: i === 2 ? "DCD8EC" : INK });
  });
  card(s, 0.6, 4.55, 12.1, 1.7, GRAY, "threshold");
  text(s, "= Return on cost", { x: 0.95, y: 4.8, w: 4.0, h: 0.6, fontSize: 24, bold: true, color: PURPLE });
  text(s, `Built when it beats ${((M.cap_rate + 0.01) * 100).toFixed(2)}%: the cap rate plus one point for development risk`,
    { x: 0.95, y: 5.4, w: 11.4, h: 0.6, fontSize: 16 });
}

// ---------- 7. costs ----------
{
  const types = ["wood walk-up", "wood frame", "wood over concrete podium", "concrete"];
  const labels = ["3-story walk-up", "5-story wood frame", "7-story podium", "12-story concrete"];
  const s = slide("Local costs make tall buildings far cheaper than national estimates did",
    "Street Level Advisors, Inclusionary Zoning Comprehensive Review for Minneapolis CPED (Dec 2024), App. C Table 1, x 1.083 to 2026 (RLB cost index). Previous: national defaults x HUD Minneapolis index.",
    "Feasibility",
    "Hard cost per gross square foot, excluding parking (priced separately at $33,300 a structured space) and soft costs. Checks: two Minneapolis project budgets from city funding applications ($218/sq ft Seven Points 2025, $188 Satori 2021) agree; permit valuations ($176k-183k a unit median) sit below, as they leave out pieces. A 2018 city-commissioned study, escalated, lands nearer the old costs. St. Paul uses the same costs x HUD's St. Paul/Minneapolis ratio (0.985 walk-up, 0.992 elevator). Full write-up: data/twin_cities/costs_research.md.");
  s.addChart(pres.charts.BAR, [
    { name: "Local (2024 Minneapolis study, in 2026 dollars)", labels, values: types.map((t) => D.costs_local[t]) },
    { name: "Previous (national x HUD index)", labels, values: types.map((t) => D.costs_old_minneapolis[t]) },
  ], chartOpts({ x: 0.6, y: 1.55, w: 12.1, h: 4.95, barDir: "col", barGrouping: "clustered", chartColors: [PURPLE, LIGHT],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "$#,##0", valAxisLabelFormatCode: "$#,##0",
    valAxisMinVal: 0, showLegend: true, legendPos: "t", barGapWidthPct: 60, catAxisLabelFontSize: 13 }));
}

// ---------- 8. rents ----------
{
  const h = D.rent_holdout;
  const share = (c) => h.find((r) => r.city === c).cohorts;
  const sm = share("minneapolis"), ss = share("st_paul");
  const lo = Math.min(sm["2016-2020"]["share_of_2021-2025_penciling_at_this_factor"], ss["2016-2020"]["share_of_2021-2025_penciling_at_this_factor"]);
  const hi = Math.max(sm["2021-2025"]["share_of_2016-2020_penciling_at_this_factor"], ss["2021-2025"]["share_of_2016-2020_penciling_at_this_factor"]);
  const s = slide(`Recent projects needed rents ${Math.round((M.rent_factor - 1) * 100)}–${Math.round((S.rent_factor - 1) * 100)}% above Zillow's to pencil`,
    "Rent level set so half of each city's recent market-rate projects, re-run as vacant lots, pencil today. Zillow ZORI x 1.10 new-construction premium.",
    "Feasibility",
    `The factor stands in for whatever is off in rents, costs or the cap rate together. Holdout test: calibrate on 2016-20 projects and about half of 2021-25 projects pencil, and the reverse (${Math.round(lo * 100)}-${Math.round(hi * 100)}%). Minneapolis cohort factors: ${sm["2016-2020"].factor} and ${sm["2021-2025"].factor}; St. Paul ${ss["2016-2020"].factor} and ${ss["2021-2025"].factor}. With the local costs the factors rose a little (1.19 to 1.25, 1.33 to 1.39): walk-ups cost slightly more than before and carry more tax.`);
  [[M, 0.6], [S, 6.85]].forEach(([c, x]) => {
    card(s, x, 1.7, 5.9, 3.4, GRAY, `${c.name} rent`);
    text(s, c.name, { x: x + 0.35, y: 1.9, w: 5.2, h: 0.45, fontSize: 18, bold: true, color: PURPLE });
    text(s, `$${fmt(c.zillow_rent)}`, { x: x + 0.35, y: 2.55, w: 2.3, h: 0.8, fontSize: 32, bold: true, color: MUTED });
    text(s, "→", { x: x + 2.55, y: 2.55, w: 0.6, h: 0.8, fontSize: 32, color: MUTED, align: "center" });
    text(s, `$${fmt(c.calibrated_rent)}`, { x: x + 3.15, y: 2.55, w: 2.5, h: 0.8, fontSize: 32, bold: true, color: PURPLE });
    text(s, `a month: Zillow-based new-build rent, scaled ${c.rent_factor.toFixed(2)}x to fit ${fmt(c.rent_projects)} recent projects`,
      { x: x + 0.35, y: 3.5, w: 5.2, h: 0.9, fontSize: 14 });
  });
  card(s, 0.6, 5.35, 12.1, 1.0, PURPLE, "holdout");
  text(s, `Stable over time: calibrated on one cohort of projects, ${Math.round(lo * 100)}–${Math.round(hi * 100)}% of the other cohort pencils (half is the target)`,
    { x: 0.95, y: 5.45, w: 11.4, h: 0.8, fontSize: 16, color: "FFFFFF", valign: "middle" });
}

// ---------- 9. tax rates ----------
{
  const cut = (c) => Math.round((1 - c.tax_buildings / c.tax_current) * 100);
  const s = slide(`The reform cuts the tax on new buildings by ${cut(S)}–${cut(M)}% and more than doubles it on land`,
    "Revenue-neutral split: land taxed at 4x the building rate. Per $1,000 of market value on a new market-rate apartment (class 4a), full bill, all taxing bodies.",
    "The tax shift",
    `Minneapolis: ${M.tax_current} today; reform ${M.tax_land} on land, ${M.tax_buildings} on buildings. St. Paul: ${S.tax_current}; ${S.tax_land} and ${S.tax_buildings}. The 2025-26 bills (HF 161 / SF 1422) would use uniform rates on tax capacity and land value instead of a literal 4:1 split; for new apartments that gives rates within 1% of these (docs/tax_split_check.md). The parcel's price changes by theta x the change in its annual tax / r (theta = 0.5).`);
  s.addChart(pres.charts.BAR, [
    { name: "Today, land and buildings", labels: ["Minneapolis", "St. Paul"], values: [M.tax_current, S.tax_current] },
    { name: "Reform, land", labels: ["Minneapolis", "St. Paul"], values: [M.tax_land, S.tax_land] },
    { name: "Reform, buildings", labels: ["Minneapolis", "St. Paul"], values: [M.tax_buildings, S.tax_buildings] },
  ], chartOpts({ x: 0.6, y: 1.55, w: 12.1, h: 4.95, barDir: "col", barGrouping: "clustered", chartColors: [LIGHT, PURPLE, MID],
    showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: "$0.00", valAxisLabelFormatCode: "$0",
    showLegend: true, legendPos: "t", barGapWidthPct: 60, catAxisLabelFontSize: 14 }));
}

// ---------- 10. conversion curve ----------
{
  const b = D.metro_fit;
  const xs = [-6, -5, -4, -3, -2, -1, 0, 1, 2, 3, 4];
  const s = slide(`Each extra point of return makes building ${Math.exp(b.slope).toFixed(2)} times as likely`,
    `Metro fit: ${fmt(b.observations)} parcel-years, ${b.built} buildings, ${b.cities} cities with building, 2021–2025 Met Council parcel rolls and permits. Slope ${b.slope.toFixed(3)} (s.e. ${b.se.toFixed(3)}).`,
    "The tax shift",
    `Each candidate parcel's yearly chance of being built = exp(level + slope x margin + site terms). Site terms: vacant lot (about 7x as likely), size of the project (twice the units, about 1.75x), land value per square foot (a stand-in for location demand). The level is set so today's chances add up to each city's actual ten-year pace (${fmt(M.ten_year_pace)} and ${fmt(S.ten_year_pace)} units a year). The reform moves only the margin; the headline is units x (chance under the reform - chance today), net of homes replaced. The curve stops rising 4 points above the threshold. Capped by the effect seen in split-rate cities (Banzhaf & Lavery 2008): ${fmt(M.evidence_ceiling)} and ${fmt(S.evidence_ceiling)} a year, not binding.`);
  s.addChart(pres.charts.LINE, [{ name: "Chance of being built", labels: xs.map((x) => (x > 0 ? "+" : "") + x), values: xs.map((x) => Math.exp(b.slope * x)) }],
    chartOpts({ x: 0.6, y: 1.55, w: 7.8, h: 4.95, chartColors: [PURPLE], lineSize: 3, lineDataSymbol: "circle", lineDataSymbolSize: 7,
      showLegend: false, valAxisLabelFormatCode: "0.0\"x\"", valAxisMinVal: 0,
      showValAxisTitle: true, valAxisTitle: "Yearly chance vs. a project right at the threshold", valAxisTitleFontSize: 11, valAxisTitleColor: "4A4A4A", valAxisTitleFontFace: "+mn-lt",
      showCatAxisTitle: true, catAxisTitle: "Margin: points of return on cost above the threshold", catAxisTitleFontSize: 11, catAxisTitleColor: "4A4A4A", catAxisTitleFontFace: "+mn-lt" }));
  card(s, 8.8, 1.75, 3.9, 4.5, GRAY, "curve notes");
  text(s, "Set to each city's pace", { x: 9.1, y: 2.0, w: 3.4, h: 0.45, fontSize: 17, bold: true, color: PURPLE });
  text(s, `Today's chances add up to ${fmt(M.ten_year_pace)} units a year in Minneapolis and ${fmt(S.ten_year_pace)} in St. Paul`, { x: 9.1, y: 2.5, w: 3.4, h: 1.2, fontSize: 14 });
  text(s, "The reform moves only the margin", { x: 9.1, y: 3.9, w: 3.4, h: 0.75, fontSize: 17, bold: true, color: PURPLE });
  text(s, "Location, lot size and vacancy stay as they are today", { x: 9.1, y: 4.65, w: 3.4, h: 0.9, fontSize: 14 });
}

// ---------- 11. headline with ranges ----------
{
  const s = slide("Minneapolis gains far more than St. Paul, in good markets and slow ones",
    "Normal market: curve set to the ten-year pace. Today's market: set to the 2024–25 pace. Ranges: hard costs ±15% and the slope ±1 standard error.",
    "The tax shift",
    `Minneapolis ${fmt(M.units_per_year)} (${fmt(M.range[0])}-${fmt(M.range[1])}); at today's market ${fmt(M.todays_market)} (${fmt(M.todays_market_range[0])}-${fmt(M.todays_market_range[1])}). St. Paul ${fmt(S.units_per_year)} (${fmt(S.range[0])}-${fmt(S.range[1])}); ${fmt(S.todays_market)} (${fmt(S.todays_market_range[0])}-${fmt(S.todays_market_range[1])}). Today's market is a low-market floor: Minneapolis permitted ${fmt(M.recent_pace)} market-rate units a year in 2024-25 (10 projects), St. Paul ${fmt(S.recent_pace)} (6 projects).`);
  const x0 = 4.2, x1 = 12.3, maxv = 420;
  const X = (v) => x0 + (v / maxv) * (x1 - x0);
  [0, 100, 200, 300, 400].forEach((v) => {
    s.addShape(pres.shapes.LINE, { x: X(v), y: 1.8, w: 0, h: 4.25, line: { color: "E2E0E6", width: 0.75 } });
    text(s, String(v), { x: X(v) - 0.4, y: 6.1, w: 0.8, h: 0.3, fontSize: 11, color: "4A4A4A", align: "center" });
  });
  const rows = [
    ["Minneapolis, normal market", M.units_per_year, M.range],
    ["Minneapolis, today's market", M.todays_market, M.todays_market_range],
    ["St. Paul, normal market", S.units_per_year, S.range],
    ["St. Paul, today's market", S.todays_market, S.todays_market_range],
  ];
  rows.forEach(([lab, v, r], i) => {
    const y = 2.15 + i * 1.0;
    text(s, lab, { x: 0.6, y: y - 0.2, w: 3.4, h: 0.4, fontSize: 14, bold: i % 2 === 0, align: "right", valign: "middle" });
    s.addShape(pres.shapes.RECTANGLE, { x: X(r[0]), y: y - 0.06, w: Math.max(X(r[1]) - X(r[0]), 0.02), h: 0.12, fill: { color: LIGHT }, line: { color: LIGHT } });
    s.addShape(pres.shapes.OVAL, { x: X(v) - 0.13, y: y - 0.13, w: 0.26, h: 0.26, fill: { color: PURPLE }, line: { color: PURPLE } });
    text(s, `${fmt(v)}  (${fmt(r[0])}–${fmt(r[1])})`, { x: X(r[1]) + 0.15, y: y - 0.2, w: 2.2, h: 0.4, fontSize: 13, color: PURPLE, valign: "middle" });
  });
  text(s, "Extra homes per year", { x: x0, y: 1.45, w: 4, h: 0.3, fontSize: 11, color: "4A4A4A" });
}

// ---------- 12. more vs bigger ----------
{
  const sm = M.split, ss = S.split;
  const s = slide("About half of Minneapolis's gain is bigger buildings on sites that get built anyway",
    "Split of each city's headline from per-parcel results: bigger = (units under the reform − units today) × today's yearly chance; more = the rest.",
    "The tax shift",
    `Minneapolis: ${fmt(sm.more)} a year from more parcels being built, ${fmt(sm.bigger)} from bigger projects (the reform changes which building pencils best, often a taller one). St. Paul: ${fmt(ss.more)} and ${fmt(ss.bigger)}. The bigger-buildings part doesn't depend on the conversion slope: refitting with a slope of about zero leaves Minneapolis at 119 and St. Paul at 2 (cities/robustness.json). By building type, Minneapolis's gain is mostly high-rise (${fmt(sm.by_building["high-rise"])}) and podium (${fmt(sm.by_building["podium"])}); St. Paul's mostly walk-ups (${fmt(ss.by_building["walk-up"])}) and low-rise (${fmt(ss.by_building["low-rise"])}).`);
  s.addChart(pres.charts.BAR, [
    { name: "More buildings", labels: ["Minneapolis", "St. Paul"], values: [sm.more, ss.more] },
    { name: "Bigger buildings", labels: ["Minneapolis", "St. Paul"], values: [sm.bigger, ss.bigger] },
  ], chartOpts({ x: 0.6, y: 1.55, w: 7.9, h: 4.95, barDir: "bar", barGrouping: "stacked", chartColors: [PURPLE, MID],
    showValue: true, dataLabelPosition: "ctr", dataLabelColor: "FFFFFF", dataLabelFormatCode: '[<5]"";#,##0',
    valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "b", catAxisOrientation: "maxMin", barGapWidthPct: 55, catAxisLabelFontSize: 14 }));
  card(s, 8.9, 1.75, 3.8, 4.5, GRAY, "split takeaway");
  text(s, "Bigger buildings", { x: 9.2, y: 2.0, w: 3.3, h: 0.45, fontSize: 17, bold: true, color: PURPLE });
  text(s, "The tax cut on buildings makes a taller project pencil best. This part holds whatever the slope.", { x: 9.2, y: 2.5, w: 3.3, h: 1.4, fontSize: 14 });
  text(s, "More buildings", { x: 9.2, y: 4.0, w: 3.3, h: 0.45, fontSize: 17, bold: true, color: PURPLE });
  text(s, "Rests on the slope. Nearly all of St. Paul's gain is this kind.", { x: 9.2, y: 4.5, w: 3.3, h: 1.2, fontSize: 14 });
}

// ---------- 13. maps ----------
{
  const s = slide("The gains concentrate downtown and along transit corridors",
    "Parcels where the reform raises expected building; darker = more extra homes a year. Base costs.",
    "The tax shift",
    `Minneapolis: ${fmt(M.map.parcels_with_gain)} parcels with a gain, led by downtown (DT) and the Transit and Corridor built-form districts. St. Paul: ${fmt(S.map.parcels_with_gain)}, along University Avenue, West 7th and downtown. Maps drawn from county parcel polygons (Hennepin, Ramsey) joined to LVTBuild results.`);
  // Minneapolis map 692x1163 (0.595), St. Paul 938x678 (1.383)
  text(s, "Minneapolis", { x: 0.6, y: 1.45, w: 5.6, h: 0.4, fontSize: 16, bold: true, color: PURPLE, align: "center" });
  const mh = 4.55, mw = mh * 692 / 1163;
  s.addImage({ path: A("map_minneapolis.png"), x: 0.6 + (5.6 - mw) / 2, y: 1.95, w: mw, h: mh, altText: "Map of Minneapolis parcels where the reform raises expected building" });
  text(s, "St. Paul", { x: 6.5, y: 1.45, w: 6.2, h: 0.4, fontSize: 16, bold: true, color: PURPLE, align: "center" });
  const sw = 6.2, sh = sw * 678 / 938;
  s.addImage({ path: A("map_st_paul.png"), x: 6.5, y: 1.95 + (4.55 - sh) / 2, w: sw, h: sh, altText: "Map of St. Paul parcels where the reform raises expected building" });
}

// ---------- 14. land release ----------
{
  const s = slide("The reform also raises holding costs on idle land, which these estimates leave out",
    "Land release channel: reported separately and never added to the units estimate. Vacant or underused parcels in zones that allow housing.",
    "The tax shift",
    `Minneapolis: ${fmt(M.release_parcels)} vacant or underused parcels (${fmt(M.release_vacant)} vacant); the reform raises the tax on all of them, by a median ${M.release_median_pct}% of land value a year. St. Paul: ${fmt(S.release_parcels)} (${fmt(S.release_vacant)} vacant), median ${S.release_median_pct}%. Descriptive only: the model gives no unit estimate for this channel, so the headline understates the reform's effect to the extent owners sell or build to escape the holding cost.`);
  [[M, 0.6], [S, 6.85]].forEach(([c, x]) => {
    card(s, x, 1.75, 5.9, 4.4, GRAY, `${c.name} land release`);
    text(s, c.name, { x: x + 0.35, y: 1.95, w: 5.2, h: 0.45, fontSize: 18, bold: true, color: PURPLE });
    text(s, fmt(c.release_parcels), { x: x + 0.35, y: 2.5, w: 5.2, h: 0.85, fontSize: 44, bold: true, color: PURPLE });
    text(s, `vacant or underused parcels pay more (${fmt(c.release_vacant)} vacant)`, { x: x + 0.35, y: 3.35, w: 5.2, h: 0.6, fontSize: 14 });
    text(s, `+${c.release_median_pct}%`, { x: x + 0.35, y: 4.2, w: 5.2, h: 0.85, fontSize: 44, bold: true, color: MID });
    text(s, "of land value a year, the median added holding cost", { x: x + 0.35, y: 5.05, w: 5.2, h: 0.6, fontSize: 14 });
  });
}

// ---------- 15. checks ----------
{
  const bm = M.backtest, bs = S.backtest;
  const s = slide("The building blocks check out against local data",
    "Sources: outputs/backtest.json and permit_match.json per city; cities/minneapolis/backtest_notes.md; docs/tax_split_check.md; data/twin_cities/costs_research.md; cities/rent_holdout.json.",
    "How far to trust it",
    `Recent projects: of ${bm.projects} Minneapolis projects, ${Math.round(bm.in_by_right_zone * 100)}% sit where the model allows apartments by right and ${Math.round(bm.fit * 100)}% fit a model building; the model's unit count is a median ${Math.round(bm.model_to_actual_units * 100)}% of the actual. St. Paul (${bs.projects} projects): ${Math.round(bs.in_by_right_zone * 100)}%, ${Math.round(bs.fit * 100)}%, ${Math.round(bs.model_to_actual_units * 100)}%. Permits: Met Council's survey gives Minneapolis ${fmt(bm.permit_units_per_year)} units a year in 5+ unit buildings, 2016-2025; Census building permits give 2,476. Taxes: St. Paul's reform rates match LVTShift within 0.2%; Minneapolis differs 2-7%, from the starting rate, not the split.`);
  const rows = [
    ["Recent projects", `${Math.round(bm.in_by_right_zone * 100)}% fall where the model allows apartments; model units are ${Math.round(bm.model_to_actual_units * 100)}% of actual (Minneapolis)`],
    ["Permit counts", `${fmt(bm.permit_units_per_year)} units a year in Met Council's survey vs. 2,476 in Census permits (Minneapolis)`],
    ["Tax rates", "St. Paul's reform rates match LVTShift within 0.2%; the 2025–26 bills' form gives apartments the same rates within 1%"],
    ["Hard costs", "The 2024 study's costs match two Minneapolis project budgets ($188–224 per sq ft)"],
    ["Rent level", "Calibrated on one cohort of projects, it fits the other (holdout passes)"],
  ];
  rows.forEach(([h, d], i) => {
    const y = 1.6 + i * 0.97;
    card(s, 0.6, y, 12.1, 0.82, i % 2 ? "FFFFFF" : GRAY, `check ${i + 1}`);
    s.addShape(pres.shapes.OVAL, { x: 0.85, y: y + 0.21, w: 0.4, h: 0.4, fill: { color: PURPLE }, line: { color: PURPLE } });
    text(s, "✓", { x: 0.85, y: y + 0.21, w: 0.4, h: 0.4, fontSize: 16, bold: true, color: "FFFFFF", align: "center", valign: "middle" });
    text(s, h, { x: 1.5, y: y + 0.11, w: 2.6, h: 0.6, fontSize: 16, bold: true, color: PURPLE, valign: "middle" });
    text(s, d, { x: 4.2, y: y + 0.06, w: 8.3, h: 0.7, fontSize: 14, valign: "middle" });
  });
}

// ---------- 16. out of sample ----------
{
  const a = D.oos["2021-2022_to_2023-2025"], b = D.oos["2021-2023_to_2024-2025"];
  const top = (o) => o.by_margin_band.find((r) => r.band === "(1, 100]");
  const s = slide("Out of sample, profitability predicts where building lands in one test but not the other",
    "Fit the curve on early years, predict later permits; compare with the same curve without margin. Log-likelihood difference, 90% bootstrap interval. cities/metro/accuracy_tests.md.",
    "How far to trust it",
    `Train 2021-23, test 2024-25: +${b.loglik_full_minus_no_margin.toFixed(2)} (90%: ${b.loglik_diff_90pct[0].toFixed(2)} to ${b.loglik_diff_90pct[1].toFixed(2)}): margin helps. Train 2021-22, test 2023-25: ${a.loglik_full_minus_no_margin.toFixed(2)} (${a.loglik_diff_90pct[0].toFixed(2)} to ${a.loglik_diff_90pct[1].toFixed(2)}): margin slightly hurts; the training slope there is about zero (${a.slope_train.slope.toFixed(2)}). On the old national costs both splits passed; the costs were not chosen by this test. In both splits, parcels clearing the threshold by more than a point got more building than the curve predicted: ${top(a).actual} permits vs ${top(a).full.toFixed(1)}, and ${top(b).actual} vs ${top(b).full.toFixed(1)}.`);
  const x0 = 4.4, x1 = 12.3, lo = -1.8, hi = 1.8;
  const X = (v) => x0 + ((v - lo) / (hi - lo)) * (x1 - x0);
  s.addShape(pres.shapes.LINE, { x: X(0), y: 1.75, w: 0, h: 2.6, line: { color: INK, width: 1 } });
  text(s, "margin hurts ←", { x: X(0) - 2.1, y: 1.45, w: 2.0, h: 0.3, fontSize: 11, color: "4A4A4A", align: "right" });
  text(s, "→ margin helps", { x: X(0) + 0.1, y: 1.45, w: 2.0, h: 0.3, fontSize: 11, color: "4A4A4A" });
  [[b, "Fit 2021–23, predict 2024–25"], [a, "Fit 2021–22, predict 2023–25"]].forEach(([o, lab], i) => {
    const y = 2.35 + i * 1.25, v = o.loglik_full_minus_no_margin, r = o.loglik_diff_90pct;
    text(s, lab, { x: 0.6, y: y - 0.2, w: 3.6, h: 0.4, fontSize: 14, bold: true, align: "right", valign: "middle" });
    s.addShape(pres.shapes.RECTANGLE, { x: X(r[0]), y: y - 0.06, w: X(r[1]) - X(r[0]), h: 0.12, fill: { color: LIGHT }, line: { color: LIGHT } });
    s.addShape(pres.shapes.OVAL, { x: X(v) - 0.13, y: y - 0.13, w: 0.26, h: 0.26, fill: { color: PURPLE }, line: { color: PURPLE } });
    text(s, `${v > 0 ? "+" : ""}${v.toFixed(2)}`, { x: (v > 0 ? X(r[1]) + 0.12 : X(r[0]) - 1.0), y: y - 0.2, w: 0.9, h: 0.4, fontSize: 14, bold: true, color: PURPLE, valign: "middle", align: v > 0 ? "left" : "right" });
  });
  card(s, 0.6, 4.75, 12.1, 1.5, GRAY, "top margin finding");
  text(s, `The most profitable sites got two to three times the building predicted (${top(a).actual} permits vs. ${top(a).full.toFixed(0)}; ${top(b).actual} vs. ${top(b).full.toFixed(0)})`,
    { x: 0.95, y: 4.9, w: 11.4, h: 0.6, fontSize: 17, bold: true, color: PURPLE });
  text(s, "Building responds to profitability at the top of the range at least as strongly as the model assumes.", { x: 0.95, y: 5.5, w: 11.4, h: 0.5, fontSize: 14 });
}

// ---------- 17. robustness ----------
{
  const rows = D.robust_city;
  const lab = (v) => ({
    "national costs x HUD index": "Old national costs", "theta 0": "Capitalization 0", "theta 1": "Capitalization 1",
    "cap rate -0.25 pt": "Cap rate −0.25 pt", "cap rate +0.25 pt": "Cap rate +0.25 pt", "underbuilt cutoff 1.0x": "Underbuilt cutoff 1.0x",
  }[v] || v.replace(/^slope ([\d.]+) \((.*)\)$/, (m, n, w) => `Slope ${n} (${w.replace("without", "fit without")})`));
  const s = slide("Costs and the slope move the headline; the other choices barely do",
    "Each variant changes one choice and recalibrates the rest. Base: Minneapolis 247, St. Paul 33 homes a year. cities/robustness.json.",
    "How far to trust it",
    "Capitalization share theta 0 or 1 (base 0.5), cap rate +/-0.25 points, and the underbuilt cutoff (1.0x vs 1.5x land value) move either city by under 15%. The old national costs give Minneapolis 139 (it has the most tall-building sites, where local costs fall most). The slope variants come from refitting the metro curve leaving one year out (0.083 to 0.233) and with block-group rents (0.003). Note the old-costs variant keeps the curve fit on local-cost margins.");
  ["minneapolis", "st_paul"].forEach((c, i) => {
    const r = rows.filter((x) => x.city === c && x.variant !== "base");
    const base = rows.find((x) => x.city === c && x.variant === "base").units_per_year;
    s.addChart(pres.charts.BAR, [{ name: "Homes a year", labels: r.map((x) => lab(x.variant)), values: r.map((x) => x.units_per_year) }],
      chartOpts({ x: 0.6 + i * 6.15, y: 1.55, w: 5.95, h: 4.95, barDir: "bar", chartColors: [PURPLE], showValue: true, dataLabelPosition: "outEnd",
        dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0", showLegend: false, catAxisOrientation: "maxMin", catAxisLabelFontSize: 11, barGapWidthPct: 45,
        showTitle: true, title: `${c === "minneapolis" ? "Minneapolis" : "St. Paul"} (base ${fmt(base)})`, titleFontSize: 15, titleColor: PURPLE, titleFontFace: "+mn-lt" }));
  });
}

// ---------- 18. location ----------
{
  const r = D.robust_curve;
  const lab = (v) => ({ base: "Base (ZIP rents + land value)", "block-group rents": "Block-group rents", "one flat rent per city": "One flat rent per city",
    "no land-value term": "No land-value term", "lots with a building only": "Lots with a building only", "suburbs only": "Suburbs only",
    "Minneapolis and St. Paul only": "Minneapolis and St. Paul only" }[v] || v.replace("without", "Without"));
  const s = slide("The biggest uncertainty is how the model separates location from profitability",
    "Metro panel refit under each choice (cities/metro/robustness_curve.py). Slope per point of return on cost; base 0.168 (s.e. 0.103).",
    "How far to trust it",
    "The slope stays positive across years and places: leaving out any one year (0.08-0.23), the suburbs alone (0.34), the two cities alone (0.12). It moves most with how location enters: finer rents (block group) or no land term push it to about zero; one flat rent per city, leaving all location to land value, pushes it to 0.93. The headline range keeps the base specification and its standard error (decided 2026-12-08); this sensitivity is the main caveat.");
  s.addChart(pres.charts.BAR, [{ name: "Slope", labels: r.map((x) => lab(x.variant)), values: r.map((x) => x.slope) }],
    chartOpts({ x: 0.6, y: 1.55, w: 8.4, h: 4.95, barDir: "bar", chartColors: [PURPLE], showValue: true, dataLabelPosition: "outEnd",
      dataLabelFormatCode: "0.00", valAxisLabelFormatCode: "0.0", showLegend: false, catAxisOrientation: "maxMin", catAxisLabelFontSize: 11, barGapWidthPct: 35 }));
  card(s, 9.3, 1.75, 3.4, 4.5, GRAY, "location takeaway");
  text(s, "Holds across years and places", { x: 9.6, y: 2.0, w: 2.9, h: 0.8, fontSize: 17, bold: true, color: PURPLE });
  text(s, "Positive whichever year or area is left out", { x: 9.6, y: 2.8, w: 2.9, h: 0.9, fontSize: 14 });
  text(s, "Moves with how location is measured", { x: 9.6, y: 3.9, w: 2.9, h: 0.8, fontSize: 17, bold: true, color: PURPLE });
  text(s, "From about 0 to 0.93 as location shifts between rents and land value", { x: 9.6, y: 4.7, w: 2.9, h: 1.1, fontSize: 14 });
}

// ---------- 19. limitations ----------
{
  const s = slide("Known limitations", "cities/metro/accuracy_tests.md, Known limitations.", "How far to trust it",
    "Each limitation and its likely direction is documented in accuracy_tests.md. The 2027 bill is reported for reintroduction in January 2027.");
  const items = [
    ["About 36 recent buildings are missing from the fit", "Built on newly platted parcels with no assessed value yet"],
    ["The curve covers only 2021–2025", "Earlier Met Council parcel rolls would need a data request"],
    ["The 2027 bill's form may differ", "Apartments are unaffected within 1%; single-family land would pay more"],
    ["No St. Paul project budgets", "Costs come from a Minneapolis study, scaled with HUD's ratio"],
    ["Location vs. profitability", "The slope's size depends on how location is measured"],
    ["Idle-land channel not in the units", "Holding-cost effects are described, not estimated"],
  ];
  items.forEach(([h, d], i) => {
    const col = i % 2, row = Math.floor(i / 2);
    const x = 0.6 + col * 6.15, y = 1.6 + row * 1.6;
    card(s, x, y, 5.95, 1.4, GRAY, `limitation ${i + 1}`);
    text(s, h, { x: x + 0.3, y: y + 0.15, w: 5.4, h: 0.5, fontSize: 16, bold: true, color: PURPLE });
    text(s, d, { x: x + 0.3, y: y + 0.68, w: 5.4, h: 0.55, fontSize: 14 });
  });
}

// ---------- 20. next steps ----------
pres.addSection({ title: "Next steps" });
{
  const s = pres.addSlide({ masterName: "CLOSING", sectionTitle: "Next steps" });
  s.addText("Proposed next steps", { placeholder: "title" });
  s.addNotes("Proposed, for team discussion; none is scheduled.");
  const steps = [
    ["Read St. Paul's project budgets", "HRA reports on Legistar, opened by hand, to check costs there"],
    ["Firm up the slope", "Add the new-plat buildings and request pre-2021 parcel rolls"],
    ["Rebuild the reform in the 2027 bill's form", "Once the bill text is introduced"],
    ["Choose what goes into external decks", "Which results, ranges and caveats to show councils and legislators"],
  ];
  steps.forEach(([h, d], i) => {
    const y = 1.75 + i * 1.15;
    s.addShape(pres.shapes.OVAL, { x: 0.8, y: y + 0.05, w: 0.6, h: 0.6, fill: { color: "FFFFFF" }, line: { color: "FFFFFF" } });
    text(s, String(i + 1), { x: 0.8, y: y + 0.05, w: 0.6, h: 0.6, fontSize: 20, bold: true, color: PURPLE, align: "center", valign: "middle" });
    text(s, h, { x: 1.7, y: y, w: 10.5, h: 0.45, fontSize: 20, bold: true, color: "FFFFFF" });
    text(s, d, { x: 1.7, y: y + 0.45, w: 10.5, h: 0.4, fontSize: 14, color: "DCD8EC" });
  });
}

(async () => {
  const out = path.join(__dirname, "twin_cities_lvtbuild.pptx");
  await pres.writeFile({ fileName: out });
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts", "apply_theme.js"));
    await applyTheme(out, THEME);
  }
  console.log("wrote", out);
})();
