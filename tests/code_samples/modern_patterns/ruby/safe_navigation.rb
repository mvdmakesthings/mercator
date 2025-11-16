# Safe Navigation Operator (&.) Test Fixture
#
# This file tests the safe navigation operator (&.), introduced in Ruby 2.3.
# The safe navigation operator allows calling methods on objects that might be nil,
# returning nil instead of raising NoMethodError.
#
# Expected Metrics:
# - safe_navigation: 9 (6 single uses + 3 in chain)
# - Total methods: 2

class UserProfile
  attr_accessor :user, :address, :preferences

  # Safe navigation in conditional
  def display_name
    # Safe navigation use #1
    user&.name || "Guest"
  end

  # Safe navigation in assignment
  def fetch_email
    # Safe navigation use #2
    @email = user&.email
  end

  # Safe navigation with method chaining
  def street_address
    # Safe navigation uses #3, #4, #5 (chain of 3)
    user&.address&.street&.capitalize
  end

  # Safe navigation in array operations
  def active_subscriptions
    # Safe navigation use #6
    user&.subscriptions&.select(&:active?)
  end

  # Safe navigation in hash access
  def notification_preference
    # Safe navigation use #7
    preferences&.dig(:notifications, :email)
  end

  # Safe navigation in comparison
  def is_premium?
    # Safe navigation use #8
    user&.subscription_tier == "premium"
  end

  # Chained safe navigation with multiple levels
  def billing_country_code
    # Safe navigation uses #9, #10, #11 (chain of 3)
    user&.billing_info&.address&.country_code&.upcase
  end
end

# Rails-style example with safe navigation
class Order
  attr_accessor :customer, :shipping_address

  def customer_phone
    # Safe navigation use #12
    customer&.phone_number
  end

  def shipping_city
    # Safe navigation use #13
    shipping_address&.city
  end

  # Traditional nil check for comparison (NO safe navigation)
  def billing_zip
    if customer && customer.billing_address
      customer.billing_address.zip
    end
  end
end
