import { useSelector } from 'react-redux';

function AnalysisCard({ title, content, score, type }) {
  if (!content && score == null) return null;

  return (
    <div className={`analysis-card ${type || ''}`}>
      <h4>{title}</h4>
      {score != null && (
        <div className="completeness-score">
          <div className="score-circle" data-score={score >= 80 ? 'good' : score >= 50 ? 'medium' : 'low'}>
            {score}%
          </div>
          <span>Completeness</span>
        </div>
      )}
      {content && <p>{content}</p>}
    </div>
  );
}

export default function AIAnalysisPanel() {
  const analysis = useSelector((state) => state.complaint.aiAnalysis);
  const hasAnalysis =
    analysis.risk_classification ||
    analysis.root_cause_recommendation ||
    analysis.capa_recommendation ||
    analysis.summary ||
    analysis.completeness_score != null;

  if (!hasAnalysis) return null;

  return (
    <div className="ai-analysis-panel">
      <h3>AI Analysis Results</h3>

      {analysis.completeness_score != null && (
        <AnalysisCard
          title="Complaint Completeness"
          score={analysis.completeness_score}
          content={
            analysis.completeness_gaps?.length > 0
              ? `Missing fields: ${analysis.completeness_gaps.join(', ')}`
              : 'All required fields are complete.'
          }
          type="completeness"
        />
      )}

      {analysis.duplicate_matches?.length > 0 && (
        <div className="analysis-card duplicate">
          <h4>Duplicate Detection</h4>
          {analysis.duplicate_matches.map((match, i) => (
            <div key={i} className="duplicate-match">
              <strong>{match.complaint_number}</strong>
              <span>Similarity: {Math.round(match.similarity_score * 100)}%</span>
              <p>{match.summary}</p>
            </div>
          ))}
        </div>
      )}

      <AnalysisCard title="Risk Classification" content={analysis.risk_classification} type="risk" />
      <AnalysisCard title="Root Cause Recommendation" content={analysis.root_cause_recommendation} type="root-cause" />
      <AnalysisCard title="CAPA Recommendation" content={analysis.capa_recommendation} type="capa" />
      <AnalysisCard title="Complaint Summary" content={analysis.summary} type="summary" />
    </div>
  );
}
