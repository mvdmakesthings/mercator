# Keyword Arguments Test Fixture
#
# This file tests keyword arguments, introduced in Ruby 2.0 and enhanced in Ruby 2.1+.
# Keyword arguments provide named parameters with optional default values,
# improving code readability and API design.
#
# Expected Metrics:
# - keyword_args: 12 (count individual keyword parameters across all methods)
# - Total methods: 5

class ApiClient
  # Method with required keyword arguments
  # Keyword args: api_key, endpoint (2 params)
  def initialize(api_key:, endpoint:)
    @api_key = api_key
    @endpoint = endpoint
  end

  # Method with optional keyword arguments
  # Keyword args: method, headers, timeout (3 params)
  def make_request(method: :get, headers: {}, timeout: 30)
    {
      method: method,
      headers: headers.merge(authorization: @api_key),
      timeout: timeout,
      endpoint: @endpoint
    }
  end

  # Method mixing required and optional keyword arguments
  # Keyword args: resource (required), id, params, format (4 params)
  def fetch_resource(resource:, id: nil, params: {}, format: :json)
    path = id ? "#{resource}/#{id}" : resource
    make_request(
      method: :get,
      headers: { accept: "application/#{format}" }
    ).merge(path: path, params: params)
  end
end

class UserService
  # Method with keyword arguments and double splat
  # Keyword args: email, password, **attributes (2 explicit + splat)
  def create_user(email:, password:, **attributes)
    user = {
      email: email,
      password_hash: hash_password(password)
    }.merge(attributes)

    save_user(user)
  end

  # Method with all optional keyword arguments
  # Keyword args: page, per_page, sort_by, order (4 params)
  def list_users(page: 1, per_page: 25, sort_by: :created_at, order: :desc)
    {
      page: page,
      per_page: per_page,
      sort: { field: sort_by, direction: order }
    }
  end

  private

  def hash_password(password)
    "hashed_#{password}"
  end

  def save_user(user)
    user
  end
end

# Rails-style controller example
class OrdersController
  # Keyword args: status, customer_id, start_date, end_date (4 params)
  def filter_orders(status: nil, customer_id: nil, start_date: nil, end_date: nil)
    filters = {}
    filters[:status] = status if status
    filters[:customer_id] = customer_id if customer_id
    filters[:created_at] = (start_date..end_date) if start_date && end_date

    apply_filters(filters)
  end

  private

  def apply_filters(filters)
    filters
  end
end

# Traditional positional arguments for comparison (NO keyword args)
class LegacyService
  def create_record(name, email, role, active)
    {
      name: name,
      email: email,
      role: role,
      active: active
    }
  end
end
