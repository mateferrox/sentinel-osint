import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { ReactFlow, Background, Controls, MiniMap, Handle, Position, MarkerType, useNodesState, type Node, type Edge, type NodeProps, BackgroundVariant } from "@xyflow/react";
import { FileCheck2, Cpu, Database, GitBranch, ShieldCheck, FileText } from "lucide-react";
import { fetchGraph, type GraphData, type GraphItem, type Kind } from "./graphApi";
import { demo, type Case, type Report } from "./api";
import "@xyflow/react/dist/style.css";
import "./graph.css";

const categories: Kind[] = [
    "analysis",
    "provider",
    "evidence",
    "verification",
    "report",
];

const labels: Record<Kind, string> = {
    analysis: "Analisi",
    provider: "Provider",
    evidence: "Evidenze",
    verification: "Verifiche",
    report: "Report AI",
};

const icons = {
    analysis: GitBranch,
    provider: Database,
    evidence: FileText,
    verification: ShieldCheck,
    report: Cpu,
};

const tones = (status: string) =>
    ["failed", "invalid"].includes(status)
        ? "#ff7972"
        : ["needs_review", "partial", "timeout", "unavailable"].includes(status)
            ? "#ffc564"
            : ["valid", "completed"].includes(status) ? "#b2f674" : "#8faab9";

type FlowNode = Node<GraphItem, "evidenceNode">;

function EntityNode({ data, selected }: NodeProps<FlowNode>) {
    const Icon = icons[data.kind];
    return (
        <div
            className={"entity-node" + (selected ? " entity-selected" : "")}
            style={{ borderColor: selected ? tones(data.status) : undefined }}
        >
            {data.kind !== "analysis" && (
                <Handle type="target" position={Position.Left} isConnectable={false} />
            )}
            <div className="entity-type">
                <Icon />
                {labels[data.kind]}
            </div>
            <div className="entity-title" title={data.title}>
                {data.title}
            </div>
            <div className="entity-state" style={{ color: tones(data.status) }}>
                ● {data.status}
            </div>
            <Handle type="source" position={Position.Right} isConnectable={false} />
        </div>
    );
}
const nodeTypes = { evidenceNode: EntityNode };

function layout(graph: GraphData): { nodes: FlowNode[]; edges: Edge[] } {
    const positions: Record<Kind, number> = {
        analysis: 0,
        provider: 1,
        evidence: 1,
        verification: 2,
        report: 1,
    };
    const count = (kind: Kind) => graph.nodes.filter((n) => n.kind === kind).length;

    const nodes: FlowNode[] = [];

    for (const kind of categories) {
        const group = graph.nodes.filter((n) => n.kind === kind);
        group.forEach((item, index) => {
            const row =
                kind === "provider"
                    ? index - count("provider")
                    : kind === "report"
                        ? Math.max(count("evidence"), 1) + index
                        : kind === "analysis" ? Math.max(count("evidence") - 1, 0) / 2 : index;

            nodes.push({
                id: item.id,
                type: "evidenceNode",
                data: item,
                position: { x: positions[kind] * 285, y: row * 115 },
            });
        });
    }

    const edges = graph.edges.map((e, i): Edge => ({
        id: "edge:" + i,
        source: e.source,
        target: e.target,
        label: e.label,
        type: "smoothstep",
        markerEnd: {
            type: MarkerType.ArrowClosed,
            color: "#73958b"
        },
        style: {
            stroke: "#56746d",
            strokeWidth: 1.4
        },
        labelStyle: {
            fill: "#bad1c9",
            fontSize: 11
        },
        labelBgStyle: {
            fill: "#0b1518"
        },
    }));

    return {
        nodes,
        edges
    };
}

function GraphCanvas({ graph }: { graph: GraphData }) {
    const initial = useMemo(() => layout(graph), [graph]);
    const [nodes, setNodes, onNodesChange] = useNodesState(initial.nodes);
    const [active, setActive] = useState<Kind[]>(categories);
    const [selectedId, select] = useState("");
    const selected = nodes.find(
        (n) => n.id === selectedId && active.includes(n.data.kind),
    )?.data;
    const visible = nodes.filter((n) => active.includes(n.data.kind));
    const ids = new Set(visible.map((n) => n.id));
    const edges = initial.edges.filter(
        (e) => ids.has(e.source) && ids.has(e.target),
    );
    return (
        <div className="graph-workbench">
            <div className="graph-toolbar">
                <div className="graph-kinds">
                    {categories.map((k) => (
                        <label key={k}>
                            <input
                                type="checkbox"
                                checked={active.includes(k)}
                                onChange={(e) =>
                                    setActive((old) =>
                                        e.target.checked ? [...old, k] : old.filter((v) => v !== k),
                                    )
                                }
                            />
                            {labels[k]}{" "}
                            <small>{graph.nodes.filter((n) => n.kind === k).length}</small>
                        </label>
                    ))}
                </div>
                <button
                    onClick={() => {
                        setNodes(initial.nodes);
                        select("");
                        setActive(categories);
                    }}
                >
                    Ripristina disposizione
                </button>
            </div>
            <div className="graph-grid">
                <div className="graph-field">
                    <ReactFlow
                        nodes={visible}
                        edges={edges}
                        nodeTypes={nodeTypes}
                        onNodesChange={onNodesChange}
                        onNodeClick={(_, node) => select(node.id)}
                        onPaneClick={() => select("")}
                        nodesConnectable={false}
                        edgesFocusable={false}
                        deleteKeyCode={null}
                        fitView
                        fitViewOptions={{ padding: 0.18 }}
                        minZoom={0.05}
                        maxZoom={2.2}
                        colorMode="dark"
                    >
                        <Background
                            variant={BackgroundVariant.Dots}
                            color="#345047"
                            gap={21}
                            size={1}
                        />
                        <Controls showInteractive={false} />
                        <MiniMap
                            position="top-right"
                            nodeColor={(n) => tones((n.data as GraphItem).status)}
                            pannable
                            zoomable
                        />
                    </ReactFlow>
                </div>
                <div className="graph-inspector">
                    <h2>
                        <FileCheck2 />
                        Dettagli nodo
                    </h2>
                    <div className="graph-details">
                        {selected ? (
                            <>
                                <small>{labels[selected.kind].toUpperCase()}</small>
                                <h3>{selected.title}</h3>
                                <div style={{ color: tones(selected.status) }}>
                                    {selected.status}
                                </div>
                                <p>{selected.detail}</p>
                                <small>ID</small>
                                <p className="graph-code">{selected.id}</p>
                                <small>RELAZIONI VISIBILI</small>
                                <p>
                                    {
                                        edges.filter(
                                            (e) =>
                                                e.source === selected.id || e.target === selected.id,
                                        ).length
                                    }
                                </p>
                            </>
                        ) : (
                            <p>Seleziona un nodo per ispezionare i metadati.</p>
                        )}
                    </div>
                </div>
            </div>
            <div className="graph-footer">
                <span>
                    {visible.length} nodi · {edges.length} relazioni visibili
                </span>
                <span>Trascina · Zoom · Seleziona</span>
            </div>
        </div>
    );
}
export function GraphView({
    cases,
    reports,
}: {
    cases: Case[];
    reports: Report[];
}) {
    const [id, setId] = useState("");
    const c = cases.find((v) => v.analysis_id === id) ?? cases[0];
    const query = useQuery({
        queryKey: [
            "graph",
            c?.analysis_id,
            demo ? reports.map((r) => r.report_id) : null,
        ],
        queryFn: () => fetchGraph(c!, reports),
        enabled: !!c,
        retry: false,
    });
    if (!c)
        return <p>Nessun caso disponibile. Avvia un'analisi di laboratorio.</p>;
    return (
        <section className="graph-panel">
            <div className="graph-header">
                <div>
                    <small>
                        LINK ANALYSIS /{" "}
                        {demo ? "FIXTURE ILLUSTRATIVA" : "RELAZIONI DEL DATABASE"}
                    </small>
                    <h2>Grafo delle evidenze</h2>
                </div>
                <select
                    aria-label="Caso del grafo"
                    value={c.analysis_id}
                    onChange={(e) => setId(e.target.value)}
                >
                    {cases.map((v) => (
                        <option key={v.analysis_id} value={v.analysis_id}>
                            {v.analysis_id}
                        </option>
                    ))}
                </select>
                <button onClick={() => query.refetch()} disabled={query.isFetching}>
                    Aggiorna
                </button>
            </div>
            {query.isPending ? (
                <p>Caricamento…</p>
            ) : query.isError ? (
                <p role="alert">Grafo non disponibile. Verifica endpoint e database.</p>
            ) : (
                <GraphCanvas
                    key={c.analysis_id + ":" + query.dataUpdatedAt}
                    graph={query.data}
                />
            )}
        </section>
    );
}