import axios from "axios";
export type Case = {
  analysis_id: string;
  created_at: string;
  status: "completed" | "partial" | "failed";
  total_results: number;
  evidence_count: number;
  average_quality_score: number | null;
};
export type Report = {
  report_id: string;
  analysis_id: string;
  provider: string;
  output: {
    executive_summary: string;
    limitations: string[];
    recommendations: string[];
    findings: {
      title: string;
      explanation: string;
      evidence_ids: string[]
    }[];
  };
};
export const demo = import.meta.env.VITE_SOURCE !== "api";
const http = axios.create({
  baseURL: "/api/v1",
  timeout: 110000
});

export const platforms = ["facebook", "instagram", "tiktok"];
export const demoProviderSelections = new Map<string, string[]>();
const anchor = Date.now();

const rows: Case[] = Array.from({ length: 36 }, (_, i) => ({
  analysis_id: "LAB-" + (3086 - i),
  created_at: new Date(
    anchor - (i * i * 7.35 + i * 17 + 9) * 60000,
  ).toISOString(),
  status: i % 13 === 5 ? "failed" : i % 5 === 1 ? "partial" : "completed",
  total_results: i % 13 === 5 ? 0 : i % 5 === 1 ? 2 : 3,
  evidence_count: i % 13 === 5 ? 0 : i % 5 === 1 ? 2 : 3,
  average_quality_score: i % 13 === 5 ? null : i % 5 === 1 ? 76 : 100,
}));

export async function history(): Promise<Case[]> {
  if (demo) {
    return rows.slice(0, 100);
  }
  return (await http.get("/analyses/?limit=100")).data.items;
}
export async function run(selected: string[]): Promise<string> {
  if (!selected.length) {
    throw Error("Seleziona un provider");
  }
  if (!demo)
    return (
      await http.post("/search/", {
        first_name: "Mario",
        last_name: "Rossi",
        location: "Padova",
        platforms: selected,
        authorized: true,
      })
    ).data.search_id;
  const id = "LAB-" + (3051 + rows.length);

  demoProviderSelections.set(id, [...selected]);
  rows.unshift({
    analysis_id: id,
    created_at: new Date().toISOString(),
    status: "completed",
    total_results: selected.length,
    evidence_count: selected.length,
    average_quality_score: 100,
  });
  return id;
}
export async function generate(c: Case): Promise<Report> {
  if (!demo) {
    return (await http.post("/intelligence/analyses/" + c.analysis_id)).data;
  }
  return {
    analysis_id: c.analysis_id,
    report_id: "R-" + c.analysis_id,
    provider: "demo",
    output: {
      executive_summary:
        "Il caso contiene " +
        c.evidence_count +
        " evidenze. " +
        (c.status === "completed" ? "Elaborazione completata." : "Il risultato è incompleto."),
      limitations: ["Dati sintetici. Nessuna identità verificata."],
      recommendations: [
        "Controlla i risultati dei singoli provider nel backend.",
      ],
      findings: [],
    },
  };
}
export async function lookup(id: string): Promise<Report> {
  return (await http.get("/intelligence/reports/" + encodeURIComponent(id))).data;
}