import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';

const sampleQuestions = [
  'Two Sum',
  'Reverse Linked List',
  'Valid Parentheses',
  'Merge Intervals',
  'Binary Tree Inorder Traversal',
];

const SearchSection: React.FC = () => {
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState<string | null>(null);
  const navigate = useNavigate();

  const filtered = sampleQuestions.filter(q =>
    q.toLowerCase().includes(search.toLowerCase())
  );

  const handleSelect = (q: string) => {
    setSelected(q);
    navigate('/solve', { state: { selectedQuestion: q } });
  };

  return (
    <div className="p-4 bg-gray-100 dark:bg-gray-800 rounded shadow flex flex-col gap-2">
      <input
        type="text"
        className="border border-gray-600 dark:border-gray-700 rounded p-2 mb-2 bg-white dark:bg-gray-700 text-gray-900 dark:text-gray-100 placeholder-gray-400 dark:placeholder-gray-400"
        placeholder="Search question"
        value={search}
        onChange={e => setSearch(e.target.value)}
      />
      <ul className="flex flex-col gap-1">
        {filtered.map(q => (
          <li
            key={q}
            className={`cursor-pointer px-2 py-1 rounded transition-colors
              ${selected === q ? 'bg-primary-600 text-white' : 'hover:bg-gray-700 dark:hover:bg-gray-600 text-gray-800 dark:text-gray-100'}`}
            onClick={() => handleSelect(q)}
          >
            {q}
          </li>
        ))}
        {filtered.length === 0 && (
          <li className="text-gray-400 text-sm">No questions found.</li>
        )}
      </ul>
    </div>
  );
};

export default SearchSection; 