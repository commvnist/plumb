module.exports = {
  extends: ['@commitlint/config-conventional'],
  parserPreset: {
    parserOpts: {
      headerPattern: /^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?(\w*)(?:\((.*)\))?!?: (.*)$/,
      breakingHeaderPattern: /^(?:\[[A-Z][A-Z0-9_]*-\d+\] )?(\w*)(?:\((.*)\))?!: (.*)$/,
    },
  },
  rules: { 'header-max-length': [2, 'always', 72] },
};
