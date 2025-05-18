import React from 'react';
import type { CodingQuestion } from '../../types/questions';

interface QuestionDetailProps {
  question: CodingQuestion | null;
}

/**
 * QuestionDetail - Component to display the details of a selected coding question
 * Shows description, constraints, examples, etc.
 */
const QuestionDetail: React.FC<QuestionDetailProps> = ({ question }) => {
  if (!question) {
    return (
      <div className="question-detail p-4 bg-white rounded-lg shadow">
        <div className="text-center py-10">
          <h3 className="text-lg font-medium text-gray-500">
            Select a question to view details
          </h3>
        </div>
      </div>
    );
  }

  return (
    <div className="question-detail p-4 bg-white rounded-lg shadow">
      <div className="question-header mb-4">
        <div className="flex justify-between items-center">
          <h2 className="text-xl font-bold">{question.title}</h2>
          <div className="flex gap-2">
            <span className={`px-2 py-1 text-xs rounded-full ${
              question.difficulty === 'easy' ? 'bg-green-100 text-green-800' : 
              question.difficulty === 'medium' ? 'bg-yellow-100 text-yellow-800' : 
              'bg-red-100 text-red-800'
            }`}>
              {question.difficulty}
            </span>
            <span className="px-2 py-1 text-xs rounded-full bg-gray-100 text-gray-800">
              {question.category}
            </span>
          </div>
        </div>
      </div>

      <div className="question-description mb-4">
        <p className="whitespace-pre-line">{question.description}</p>
      </div>

      {question.constraints.length > 0 && (
        <div className="question-constraints mb-4">
          <h3 className="text-md font-semibold mb-2">Constraints:</h3>
          <ul className="list-disc pl-5 space-y-1">
            {question.constraints.map((constraint, index) => (
              <li key={index} className="text-sm">{constraint}</li>
            ))}
          </ul>
        </div>
      )}

      {question.examples.length > 0 && (
        <div className="question-examples mb-4">
          <h3 className="text-md font-semibold mb-2">Examples:</h3>
          <div className="space-y-3">
            {question.examples.map((example, index) => (
              <div key={index} className="example bg-gray-50 p-3 rounded-lg">
                <div className="mb-1">
                  <span className="font-medium">Input:</span> <code>{example.input}</code>
                </div>
                <div className="mb-1">
                  <span className="font-medium">Output:</span> <code>{example.output}</code>
                </div>
                {example.explanation && (
                  <div>
                    <span className="font-medium">Explanation:</span> {example.explanation}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default QuestionDetail;
