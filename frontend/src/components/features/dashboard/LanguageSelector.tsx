import React, { useState } from 'react';

const languages = ['Java', 'C++', 'Python'];

const LanguageSelector: React.FC = () => {
  const [selected, setSelected] = useState('Python');

  return (
    <div className="flex flex-col gap-2">
      <div className="font-semibold mb-1">Language</div>
      <div className="flex gap-2">
        {languages.map(lang => (
          <button
            key={lang}
            className={`px-3 py-1 rounded border ${selected === lang ? 'bg-blue-600 text-white' : 'bg-white text-gray-800'}`}
            onClick={() => setSelected(lang)}
          >
            {lang}
          </button>
        ))}
      </div>
    </div>
  );
};

export default LanguageSelector; 