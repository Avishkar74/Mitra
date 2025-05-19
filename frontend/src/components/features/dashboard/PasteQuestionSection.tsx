import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const PasteQuestionSection: React.FC = () => {
  const [question, setQuestion] = useState('');
  const navigate = useNavigate();

  const handleChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setQuestion(e.target.value);
  };

  const handleStartSolving = () => {
    if (question.trim()) {
      navigate('/solve', { state: { pastedQuestion: question } });
    }
  };

  return (
    <div className="p-4 bg-gray-100 dark:bg-gray-800 rounded shadow flex flex-col gap-2">
      <label htmlFor="paste-question" className="font-semibold mb-1 text-gray-700 dark:text-gray-200">Paste Question</label>
      <textarea
        id="paste-question"
        className="border border-gray-600 dark:border-gray-700 rounded p-2 min-h-[80px] bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-400"
        value={question}
        onChange={handleChange}
        placeholder="Paste your coding question here..."
      />
      <button
        className={`mt-2 px-4 py-2 rounded font-semibold transition-colors
          ${question.trim() ? 'bg-primary-600 hover:bg-primary-500 text-white' : 'bg-primary-300 text-gray-200 cursor-not-allowed'}`}
        onClick={handleStartSolving}
        disabled={!question.trim()}
      >
        Start Solving
      </button>
    </div>
  );
};

export default PasteQuestionSection; 