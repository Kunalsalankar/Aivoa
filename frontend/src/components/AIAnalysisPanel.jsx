import { useSelector } from 'react-redux';
import { useState, useMemo } from 'react';

function AnalysisCard({ title, content, score, type }) {
  const [expanded, setExpanded] = useState(false);
  // sanitize content produced by LLMs (strip markdown, control 'na' placeholders)
  const sanitizeContent = (txt) => {
    if (!txt && txt !== 0) return '';
    let s = String(txt);
    // remove common markdown bold/italic markers
    s = s.replace(/\*\*(.*?)\*\*/g, '$1');
    s = s.replace(/__(.*?)__/g, '$1');
    s = s.replace(/\*(.*?)\*/g, '$1');
    s = s.replace(/`{1,3}(.*?)`{1,3}/g, '$1');
    // remove repeated asterisks or underscores leftover
    s = s.replace(/[\*_]{2,}/g, '');
    // normalize whitespace and control chars
    s = s.replace(/\r\n?/g, '\n');
    s = s.replace(/[\x00-\x08\x0b\x0c\x0e-\x1f]/g, '');
    // collapse multiple blank lines
    s = s.replace(/\n{3,}/g, '\n\n');
    s = s.trim();
    // treat common NA variants as empty
    if (/^\s*(n\/?a|na|not available)\s*$/i.test(s)) return '';
    return s;
  };

  const cleanedContent = sanitizeContent(content);
  if (!cleanedContent && score == null) return null;

  const short = useMemo(() => {
    if (!cleanedContent) return '';
    const s = cleanedContent;
    return s.length > 240 ? s.slice(0, 240).trim() + '…' : s;
  }, [cleanedContent]);

  const copy = async () => {
    try {
      await navigator.clipboard.writeText(content || '');
    } catch (e) {
      // ignore
    }
  };

  return (
    <div className={`analysis-card ${type || ''}`}>
      <div className="analysis-card-header">
        <h4>{title}</h4>
        <div className="card-actions">
          {content && (
            <>
              <button className="small-btn" onClick={() => setExpanded((v) => !v)}>{expanded ? 'Collapse' : 'Expand'}</button>
              <button className="small-btn" onClick={copy}>Copy</button>
            </>
          )}
        </div>
      </div>

      {score != null && (
        <div className="completeness-score">
          <div className="score-circle" data-score={score >= 80 ? 'good' : score >= 50 ? 'medium' : 'low'}>
            {score}%
          </div>
          <span>Completeness</span>
        </div>
      )}

      {cleanedContent && <p>{expanded ? cleanedContent : short}</p>}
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

  const downloadReport = () => {
    const parts = [];
    parts.push('COMPLAINT ANALYSIS REPORT');
    parts.push('\n');
    if (analysis.completeness_score != null) {
      parts.push(`Completeness: ${analysis.completeness_score}%`);
      parts.push(analysis.completeness_gaps?.length ? `Gaps: ${analysis.completeness_gaps.join(', ')}` : 'All required fields are complete.');
      parts.push('\n');
    }
    if (analysis.risk_classification) {
      parts.push('RISK CLASSIFICATION:');
      parts.push(analysis.risk_classification);
      parts.push('\n');
    }
    if (analysis.root_cause_recommendation) {
      parts.push('ROOT CAUSE RECOMMENDATION:');
      parts.push(analysis.root_cause_recommendation);
      parts.push('\n');
    }
    if (analysis.capa_recommendation) {
      parts.push('CAPA RECOMMENDATION:');
      parts.push(analysis.capa_recommendation);
      parts.push('\n');
    }
    if (analysis.summary) {
      parts.push('SUMMARY:');
      parts.push(analysis.summary);
      parts.push('\n');
    }

    const blob = new Blob([parts.join('\n')], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'complaint_analysis.txt';
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
  };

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
