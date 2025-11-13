# Comprehensive Rails patterns test fixture
# Contains realistic examples of framework patterns for detection testing

# Rails ActiveRecord model with validations and associations
class User < ApplicationRecord
  # Associations
  has_many :posts, dependent: :destroy
  has_many :comments
  has_one :profile, dependent: :destroy
  belongs_to :organization, optional: true
  has_many :likes, as: :likeable
  has_one_attached :avatar
  has_many_attached :documents

  # Validations
  validates :email, presence: true, uniqueness: true
  validates :username, presence: true, length: { minimum: 3, maximum: 50 }
  validates_presence_of :first_name, :last_name
  validates_format_of :email, with: /\A[\w+\-.]+@[a-z\d\-.]+\.[a-z]+\z/i
  validates_numericality_of :age, greater_than_or_equal_to: 18
  validates_inclusion_of :role, in: %w[admin moderator user]
  validate :custom_validation_method

  # Callbacks
  before_validation :normalize_email
  before_save :encrypt_password
  after_create :send_welcome_email
  after_save :update_cache
  before_destroy :cleanup_resources
  after_commit :notify_admins, on: :create
  after_rollback :log_failure

  # Scopes
  scope :active, -> { where(active: true) }
  scope :recent, -> { order(created_at: :desc).limit(10) }
  default_scope { where(deleted_at: nil) }

  # Delegations
  delegate :name, :address, to: :organization, prefix: true
  delegate_missing_to :profile

  # Custom validation
  def custom_validation_method
    errors.add(:base, "Invalid configuration") if invalid_config?
  end

  private

  def normalize_email
    self.email = email.downcase.strip
  end

  def encrypt_password
    # Password encryption logic
  end

  def send_welcome_email
    UserMailer.welcome_email(self).deliver_later
  end

  def update_cache
    # Cache update logic
  end

  def cleanup_resources
    # Cleanup logic
  end

  def notify_admins
    # Notification logic
  end

  def log_failure
    # Logging logic
  end

  def invalid_config?
    false
  end
end

# Rails Controller with filters
class UsersController < ApplicationController
  before_action :authenticate_user!
  before_action :set_user, only: [:show, :edit, :update, :destroy]
  after_action :log_activity
  around_action :wrap_in_transaction, only: [:create, :update]
  skip_before_action :verify_authenticity_token, only: :create

  def index
    @users = User.active.recent
  end

  def show
    # Shows user
  end

  def create
    @user = User.new(user_params)
    if @user.save
      redirect_to @user
    else
      render :new
    end
  end

  def update
    if @user.update(user_params)
      redirect_to @user
    else
      render :edit
    end
  end

  def destroy
    @user.destroy
    redirect_to users_url
  end

  private

  def set_user
    @user = User.find(params[:id])
  end

  def user_params
    params.require(:user).permit(:email, :username, :first_name, :last_name)
  end

  def log_activity
    # Logging logic
  end

  def wrap_in_transaction
    ActiveRecord::Base.transaction do
      yield
    end
  end
end

# Rails Concern module
module Searchable
  extend ActiveSupport::Concern

  included do
    scope :search, ->(query) { where("name LIKE ?", "%#{query}%") }
  end

  class_methods do
    def find_by_keyword(keyword)
      search(keyword).first
    end
  end

  def searchable_fields
    [:name, :description]
  end
end

# Model with concern
class Post < ApplicationRecord
  include Searchable
  include Taggable
  extend FriendlyId

  belongs_to :user
  has_many :comments, dependent: :destroy
  has_many :likes, as: :likeable

  validates_presence_of :title, :content
  validates_length_of :title, minimum: 5, maximum: 200
  validates_associated :user

  before_save :generate_slug
  after_create :notify_followers
  around_save :log_changes

  scope :published, -> { where(published: true) }
  scope :by_date, ->(date) { where(created_at: date.all_day) }

  private

  def generate_slug
    self.slug = title.parameterize
  end

  def notify_followers
    # Notification logic
  end

  def log_changes
    Rails.logger.info "Saving post"
    yield
    Rails.logger.info "Post saved"
  end
end

# RSpec test with test helper patterns
RSpec.describe User, type: :model do
  describe "validations" do
    subject { build(:user) }

    let(:user) { create(:user) }
    let!(:admin) { create(:user, role: "admin") }

    before do
      @original_config = Rails.configuration.some_setting
    end

    after do
      Rails.configuration.some_setting = @original_config
    end

    context "when email is present" do
      it "is valid" do
        expect(user).to be_valid
      end
    end

    context "when email is missing" do
      it "is invalid" do
        user.email = nil
        expect(user).not_to be_valid
      end
    end

    shared_examples "a valid user" do
      it "saves successfully" do
        expect(subject.save).to be true
      end
    end

    it_behaves_like "a valid user"
  end

  describe "associations" do
    it { should have_many(:posts) }
    it { should belong_to(:organization) }
  end
end

# Module with multiple callbacks
module Auditable
  extend ActiveSupport::Concern

  included do
    after_create :log_creation
    after_update :log_update
    after_destroy :log_deletion
    before_validation :set_audit_fields
  end

  private

  def log_creation
    AuditLog.create(action: "create", record: self)
  end

  def log_update
    AuditLog.create(action: "update", record: self)
  end

  def log_deletion
    AuditLog.create(action: "delete", record: self)
  end

  def set_audit_fields
    self.updated_by = Current.user
  end
end

# Controller with multiple filter types
class ArticlesController < ApplicationController
  prepend_before_action :load_feature_flags
  before_action :authenticate_user!
  before_action :set_article, only: [:show, :edit]
  append_after_action :track_view
  skip_before_action :verify_authenticity_token, if: :api_request?
  around_action :catch_errors

  def show
    # Show article
  end

  private

  def load_feature_flags
    @feature_flags = FeatureFlag.all
  end

  def set_article
    @article = Article.find(params[:id])
  end

  def track_view
    Analytics.track("article_view", article_id: @article.id)
  end

  def api_request?
    request.format.json?
  end

  def catch_errors
    yield
  rescue StandardError => e
    Rails.logger.error(e.message)
  end
end
