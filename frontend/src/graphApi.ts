import axios from "axios";
import { demo, demoProviderSelections, platforms, type Case, type Report } from "./api";

export type Kind = "analysis" | "provider" | "evidence" | "verification" | "report";

export type GraphItem = {
    id: string;
    kind: Kind;
    title: string;
    status: string;
    detail: string;
};

export type GraphLink = {
    source: string;
    target: string;
    label: string
};

export type GraphData = {
    nodes: GraphItem[];
    edges: GraphLink[];
    simulated: true;
};

export async function fetchGraph(c: Case, reports: Report[],): Promise<GraphData> {
    if (!demo) {
        const { data } = await axios.get<GraphData>("/api/v1/graph/" + encodeURIComponent(c.analysis_id));

        if (data.simulated !== true) {
            throw Error("Solo laboratorio");
        }
        return data;
    }

    const nodes: GraphItem[] = [];
    const edges: GraphLink[] = [];
    const root = "analysis:" + c.analysis_id;

    function add(id: string, kind: Kind, title: string, status: string, detail: string, parent?: string, label = "") {
        nodes.push({
            id,
            kind,
            title,
            status,
            detail
        });

        if (parent) {
            edges.push({
                source: parent,
                target: id,
                label
            });
        }
    }
    add(root, "analysis", c.analysis_id, c.status, "Caso sintetico di laboratorio.");

    const selected = demoProviderSelections.get(c.analysis_id) ?? platforms;

    selected.forEach((platform, index) => {
        const status =
            c.status === "failed" ? "failed" : c.status === "partial" && index === selected.length - 1 ? "timeout" : "completed";

        add("provider:" + platform, "provider", platform, status, "Provider della fixture dimostrativa.", root, "esegue");
    });

    for (let i = 0; i < c.evidence_count; i++) {
        const id = "ev:" + i;
        add(id, "evidence", "EV-" + String(i + 1).padStart(3, "0"), "unverified", "Evidenza illustrativa generata dal conteggio demo.", root, "contiene");
        add("check:" + i, "verification", "Controllo " + (i + 1), c.status === "partial" && i === 0 ? "needs_review" : "valid", "Esito illustrativo. La qualità tecnica non conferma identità.", id, "valutata da");
    }

    for (const r of reports.filter((r) => r.analysis_id === c.analysis_id)) {
        add("report:" + r.report_id, "report", "Report AI", "needs_review", "Report demo generato nella sessione.", root, "report AI");
    }

    return {
        nodes,
        edges,
        simulated: true
    };
}