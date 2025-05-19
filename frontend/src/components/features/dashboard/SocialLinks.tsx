import React from 'react';

const SocialLinks: React.FC = () => {
  return (
    <div className="flex flex-col gap-2 mt-4">
      <a href="#" className="text-blue-600 hover:underline">GitHub</a>
      <a href="#" className="text-blue-600 hover:underline">LeetCode</a>
      <a href="#" className="text-blue-600 hover:underline">LinkedIn</a>
    </div>
  );
};

export default SocialLinks; 