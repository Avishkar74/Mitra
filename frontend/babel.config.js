// babel.config.js
export default {
  presets: [
    ['@babel/preset-env', {
      targets: { node: 'current' },
      modules: false // Preserve ES modules
    }],
    '@babel/preset-react',
    '@babel/preset-typescript',
  ],
  env: {
    test: {
      presets: [
        ['@babel/preset-env', {
          targets: { node: 'current' },
          modules: 'auto' // Allow Jest to transform modules in test environment
        }]
      ]
    }
  }
};
