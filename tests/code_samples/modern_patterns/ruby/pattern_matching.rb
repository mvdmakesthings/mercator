# Pattern Matching Test Fixture
#
# This file tests pattern matching, introduced experimentally in Ruby 2.7
# and stabilized in Ruby 3.0. Pattern matching provides powerful destructuring
# and matching capabilities using case/in expressions.
#
# Expected Metrics:
# - pattern_matching: 4 (3 case/in expressions + 1 rightward assignment)
# - Total methods: 4

class ResponseHandler
  # Pattern matching use #1: case/in expression with hash patterns
  def handle_response(response)
    case response
    in { status: 200, body: body }
      { success: true, data: body }
    in { status: 404 }
      { success: false, error: "Not found" }
    in { status: 500, message: msg }
      { success: false, error: msg }
    else
      { success: false, error: "Unknown error" }
    end
  end

  # Pattern matching use #2: case/in with array patterns
  def parse_coordinates(input)
    case input
    in [x, y]
      { x: x, y: y, dimension: "2D" }
    in [x, y, z]
      { x: x, y: y, z: z, dimension: "3D" }
    in []
      { error: "Empty coordinates" }
    else
      { error: "Invalid format" }
    end
  end
end

class DataValidator
  # Pattern matching use #3: case/in with guards
  def validate_user(user)
    case user
    in { name: String => name, age: Integer => age } if age >= 18
      { valid: true, adult: true, name: name }
    in { name: String => name, age: Integer => age } if age < 18
      { valid: true, adult: false, name: name }
    in { name: String }
      { valid: false, error: "Missing age" }
    else
      { valid: false, error: "Invalid user data" }
    end
  end

  # Pattern matching use #4: Rightward assignment with =>
  def extract_config(data)
    data => { host:, port:, **options }

    {
      host: host,
      port: port,
      options: options
    }
  end
end

# Rails-style example with pattern matching
class EventProcessor
  # Pattern matching use #5: case/in with type patterns
  def process_event(event)
    case event
    in { type: "user.created", payload: { id:, email: } }
      send_welcome_email(id, email)
    in { type: "user.deleted", payload: { id: } }
      cleanup_user_data(id)
    in { type: "order.placed", payload: { order_id:, amount: } }
      process_payment(order_id, amount)
    else
      log_unknown_event(event)
    end
  end

  private

  def send_welcome_email(id, email)
    { action: "email_sent", id: id, email: email }
  end

  def cleanup_user_data(id)
    { action: "cleanup", id: id }
  end

  def process_payment(order_id, amount)
    { action: "payment", order_id: order_id, amount: amount }
  end

  def log_unknown_event(event)
    { action: "log", event: event }
  end
end

# Traditional case/when for comparison (NO pattern matching)
class LegacyHandler
  def handle_status(code)
    case code
    when 200
      "OK"
    when 404
      "Not Found"
    when 500
      "Server Error"
    else
      "Unknown"
    end
  end
end
