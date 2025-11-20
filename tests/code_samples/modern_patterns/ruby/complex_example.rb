# Complex Ruby Modern Patterns Example
#
# This file combines all modern Ruby patterns to test comprehensive detection
# and calculation of modernization score. It represents a realistic Rails-style
# service class using modern Ruby idioms.
#
# Expected Metrics:
# - string_interpolation: 5+
# - safe_navigation: 8
# - symbol_to_proc: 6
# - frozen_strings: 3+
# - keyword_args: 9
# - pattern_matching: 3
# - endless_methods: 5
# - Total modern pattern uses: 39+
# - Modernization score: >60 (high usage of modern patterns)

# Frozen string constants (pattern #1, #2, #3)
DEFAULT_EVENT_TYPES = %i[login logout purchase view_product].freeze
ADMIN_ROLES = %w[admin superadmin moderator].freeze
ERROR_MESSAGE = "An error occurred".freeze

class UserAnalyticsService
  attr_reader :users, :events

  # Keyword args: users, events (2 params)
  def initialize(users:, events:)
    @users = users
    @events = events
  end

  # Endless method use #1
  def total_users = users.size

  # Endless method use #2 with safe navigation
  def active_users_count = users.count(&:active?) # Symbol-to-proc #1

  # Method with keyword arguments and modern patterns
  # Keyword args: user_id, start_date, end_date, event_type (4 params)
  def user_activity_summary(user_id:, start_date: nil, end_date: nil, event_type: nil)
    user = find_user(user_id)

    # Safe navigation uses #1, #2
    # String interpolation: #1
    return { error: "User #{user_id} not found" } unless user&.active?

    user_events = filter_events(
      user_id: user_id,
      start_date: start_date,
      end_date: end_date,
      event_type: event_type
    )

    # Symbol-to-proc #2, #3
    event_types = user_events.map(&:type).uniq

    # Safe navigation use #3
    last_login = user&.last_login_at&.strftime("%Y-%m-%d") # Safe navigation #4

    {
      user_id: user_id,
      # Safe navigation use #5
      username: user&.username,
      event_count: user_events.size,
      event_types: event_types,
      last_login: last_login
    }
  end

  # Pattern matching use #1: case/in expression
  def categorize_user(user)
    case user
    in { role: "admin", active: true }
      :active_admin
    in { role: "admin", active: false }
      :inactive_admin
    in { premium: true, subscription_ends_at: date } if date > Time.now
      :active_premium
    in { premium: true }
      :expired_premium
    else
      :regular_user
    end
  end

  # Keyword args: status, min_events (2 params)
  def generate_report(status: :all, min_events: 0)
    filtered_users = case status
                     when :active
                       # Symbol-to-proc #4
                       users.select(&:active?)
                     when :premium
                       # Symbol-to-proc #5
                       users.select(&:premium?)
                     else
                       users
                     end

    # Symbol-to-proc #6
    user_stats = filtered_users.map(&:id).map do |user_id|
      calculate_user_stats(user_id: user_id, min_events: min_events)
    end

    user_stats.compact
  end

  # Endless method use #3
  def premium_users = users.select(&:premium?) # Symbol-to-proc #7

  # Endless method use #4 with safe navigation
  def average_user_age = users.map(&:age).compact.sum / users.size.to_f # Symbol-to-proc #8

  private

  def find_user(user_id)
    users.find { |u| u.id == user_id }
  end

  # Keyword args: user_id, start_date, end_date, event_type (4 params)
  def filter_events(user_id:, start_date:, end_date:, event_type:)
    filtered = events.select { |e| e.user_id == user_id }
    filtered = filtered.select { |e| e.created_at >= start_date } if start_date
    filtered = filtered.select { |e| e.created_at <= end_date } if end_date
    filtered = filtered.select { |e| e.type == event_type } if event_type
    filtered
  end

  # Keyword args: user_id, min_events (2 params)
  def calculate_user_stats(user_id:, min_events:)
    user = find_user(user_id)

    # Safe navigation use #6
    # String interpolation: #2, #3
    puts "Calculating stats for user #{user_id} with min_events=#{min_events}"
    return nil unless user&.active?

    user_events = events.select { |e| e.user_id == user_id }

    return nil if user_events.size < min_events

    # Safe navigation uses #7, #8
    {
      user_id: user_id,
      username: user&.username,
      event_count: user_events.size,
      category: categorize_user(user),
      last_event: user_events.last&.created_at
    }
  end

  # Pattern matching use #2: Rightward assignment
  def extract_user_info(user_data)
    user_data => { id:, name:, email:, **metadata }

    {
      id: id,
      name: name,
      email: email,
      metadata: metadata
    }
  end

  # Pattern matching use #3: case/in with array patterns
  def process_bulk_action(action)
    case action
    in [:create, { user_id:, **attrs }]
      create_user(user_id, attrs)
    in [:update, { user_id:, **attrs }]
      update_user(user_id, attrs)
    in [:delete, user_id]
      delete_user(user_id)
    else
      { error: "Unknown action" }
    end
  end

  def create_user(user_id, attrs)
    # String interpolation: #4
    puts "Creating user with ID #{user_id}"
    { action: :created, user_id: user_id, attrs: attrs }
  end

  def update_user(user_id, attrs)
    # String interpolation: #5
    puts "Updating user #{user_id}: #{attrs.inspect}"
    { action: :updated, user_id: user_id, attrs: attrs }
  end

  # Endless method use #5
  def delete_user(user_id) = { action: :deleted, user_id: user_id }
end

# Supporting classes for context
class User
  attr_reader :id, :username, :email, :role, :active, :premium, :age, :last_login_at, :subscription_ends_at

  def initialize(id, username, email, role, active, premium, age)
    @id = id
    @username = username
    @email = email
    @role = role
    @active = active
    @premium = premium
    @age = age
    @last_login_at = Time.now
    @subscription_ends_at = Time.now + 30 * 24 * 60 * 60
  end

  def active? = active
  def premium? = premium
end

class Event
  attr_reader :id, :user_id, :type, :created_at

  def initialize(id, user_id, type)
    @id = id
    @user_id = user_id
    @type = type
    @created_at = Time.now
  end
end
