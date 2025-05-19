import React from 'react';

const ProgressSection: React.FC = () => {
  // Static data for now
  const totalSolved = 1;
  const totalQuestions = 15;
  const easy = 1, medium = 0, hard = 0;
  const perDifficulty = 5;

  return (
    <div className="flex flex-col items-center gap-4">
      {/* Circular Progress (simple text for now) */}
      <div className="w-24 h-24 flex items-center justify-center rounded-full border-4 border-blue-600 text-2xl font-bold">
        {`${totalSolved}/${totalQuestions}`}<br />
        <span className="text-sm font-normal">Solved</span>
      </div>
      {/* Difficulty Progress */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center gap-2">
          <span className="bg-green-200 px-2 py-1 rounded">Easy</span>
          <span>{easy}/{perDifficulty}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="bg-yellow-200 px-2 py-1 rounded">Medium</span>
          <span>{medium}/{perDifficulty}</span>
        </div>
        <div className="flex items-center gap-2">
          <span className="bg-red-200 px-2 py-1 rounded">Hard</span>
          <span>{hard}/{perDifficulty}</span>
        </div>
      </div>
    </div>
  );
};

export default ProgressSection; 