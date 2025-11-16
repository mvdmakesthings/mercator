# Ruby without type documentation

class LegacyClass
  def process_data(data, options)
    data.map { |item| transform(item, options) }
  end

  def calculate(x, y)
    x + y
  end
end
