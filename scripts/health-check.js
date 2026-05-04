/**
 * Qwenpaw Health Check — Capability Evolver Integration
 * 
 * Usage: node scripts/health-check.js analyze [logs...]
 *        node scripts/health-check.js evolve
 *        node scripts/health-check.js status
 * 
 * Post-session: cat session logs, analyze patterns, generate improvement plan.
 */

const path = require('path');
const { handleAnalyze, handleEvolve, handleStatus } = require(
  path.join(__dirname, '..', 'skills', 'custom', 'Capability-Evolver', 'handler.js')
);

const action = process.argv[2] || 'status';

if (action === 'status') {
  console.log(JSON.stringify(handleStatus(), null, 2));
  process.exit(0);
}

if (action === 'analyze' || action === 'evolve') {
  // Collect session logs from arguments or stdin
  let logs = [];
  
  if (process.argv[3]) {
    try {
      logs = JSON.parse(process.argv[3]);
    } catch {
      logs = process.argv.slice(3).map(msg => ({
        timestamp: new Date().toISOString(),
        level: 'info',
        message: msg,
        context: 'session'
      }));
    }
  }

  if (logs.length === 0) {
    console.log(JSON.stringify({ error: 'No logs provided. Pass JSON array or messages as arguments.' }, null, 2));
    process.exit(1);
  }

  if (action === 'analyze') {
    const result = handleAnalyze(logs);
    console.log(JSON.stringify({
      health_score: result.health_score,
      total_logs: result.summary.total_logs,
      errors: result.summary.error_count,
      warnings: result.summary.warn_count,
      patterns: result.patterns,
      recommendations: result.recommendations
    }, null, 2));
  } else {
    const strategy = process.env.EVOLVE_STRATEGY || 'auto';
    const result = handleEvolve(logs, strategy);
    console.log(JSON.stringify({
      evolution_id: result.evolution_id,
      strategy: result.strategy,
      health_before: result.estimated_improvement,
      recommendations: result.recommendations
    }, null, 2));
  }
}
