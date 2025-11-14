/**
 * JavaScript without type annotations.
 */

function processData(data, options) {
  return data.map(item => transform(item, options));
}
