/**
 * Совместимость: часть компонентов импортирует useOntology/OntologyContext,
 * хотя контекст реализован в CognitiveContext.jsx.
 */
import { useCognitive } from './CognitiveContext.jsx';

export { CognitiveProvider as OntologyProvider } from './CognitiveContext.jsx';
export { default } from './CognitiveContext.jsx';

export const useOntology = useCognitive;
