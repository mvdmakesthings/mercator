# Symbol-to-Proc Shorthand Test Fixture
#
# This file tests the symbol-to-proc (&:method_name) pattern, introduced in Ruby 1.8.7.
# Symbol-to-proc is a shorthand for passing a block that calls a single method.
#
# Expected Metrics:
# - symbol_to_proc: 5
# - Total methods: 1

class DataProcessor
  def process_records(records)
    # Symbol-to-proc use #1
    active_records = records.select(&:active?)

    # Symbol-to-proc use #2
    names = active_records.map(&:name)

    # Symbol-to-proc use #3
    sorted_names = names.sort_by(&:downcase)

    # Symbol-to-proc use #4
    unique_ids = records.map(&:id).uniq

    # Symbol-to-proc use #5
    published_count = records.count(&:published?)

    # Traditional block for comparison (NO symbol-to-proc)
    filtered = records.select { |r| r.status == "approved" }

    # Another traditional block (NO symbol-to-proc)
    transformed = records.map { |r| r.name.upcase }

    {
      active: active_records,
      names: sorted_names,
      unique_ids: unique_ids,
      published_count: published_count
    }
  end
end

# Rails-style examples
module ReportGenerator
  def self.generate_summary(users)
    # Symbol-to-proc use #6
    emails = users.map(&:email)

    # Symbol-to-proc use #7
    admin_users = users.select(&:admin?)

    # Symbol-to-proc use #8
    user_names = users.map(&:full_name).compact

    {
      total: users.size,
      emails: emails,
      admins: admin_users.size,
      names: user_names
    }
  end

  def self.calculate_totals(orders)
    # Symbol-to-proc use #9
    order_totals = orders.map(&:total)

    # Symbol-to-proc use #10
    sum = order_totals.reduce(&:+)

    sum
  end
end
