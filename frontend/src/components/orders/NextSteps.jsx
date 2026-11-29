import { Info } from "lucide-react";

export default function NextSteps({ steps }) {
  return (
    <div className="card blue">
      <div className="row" style={{ alignItems: "flex-start" }}>
        <Info color="#1a58a0" />
        <div><b>What happens next?</b>
          <ol className="steps">{steps.map((s) => <li key={s}>{s}</li>)}</ol></div>
      </div>
    </div>
  );
}
