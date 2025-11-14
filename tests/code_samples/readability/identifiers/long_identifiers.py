"""
Test fixture for overly long identifier names.

This module contains identifiers that are too verbose (>25 characters)
and should be penalized for reducing readability.

Poor practices demonstrated:
- Excessively long function names (>30 characters)
- Very verbose parameter names
- Unnecessary verbosity in variable names
"""


class VeryLongClassNameThatIsUnnecessarilyVerbose:
    """Class name is too long (>25 chars)."""

    def __init__(self, configuration_parameter_for_initialization):
        self.configuration_parameter = configuration_parameter_for_initialization
        self.temporary_storage_for_intermediate_calculations = []

    def calculate_the_total_sum_of_all_numbers_in_the_provided_list(
        self,
        list_of_numbers_to_be_summed_together
    ):
        """Excessively long function and parameter names."""
        running_total_of_all_numbers_combined = 0
        for individual_number_from_the_list in list_of_numbers_to_be_summed_together:
            running_total_of_all_numbers_combined += individual_number_from_the_list
        return running_total_of_all_numbers_combined

    def validate_email_address_format_and_check_domain_exists(
        self,
        user_email_address_to_be_validated
    ):
        """Function name >30 chars."""
        email_address_validation_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return self.check_if_string_matches_regular_expression_pattern(
            email_address_validation_pattern,
            user_email_address_to_be_validated
        )

    def check_if_string_matches_regular_expression_pattern(
        self,
        regular_expression_pattern_string,
        string_to_be_tested_against_pattern
    ):
        """All identifiers excessively long."""
        import re
        regex_match_result = re.match(
            regular_expression_pattern_string,
            string_to_be_tested_against_pattern
        )
        return regex_match_result is not None


class DatabaseConnectionManagerForUserAccountOperations:
    """Class name too long (>25 chars)."""

    def __init__(self, database_connection_string_for_production_server):
        self.connection_string = database_connection_string_for_production_server
        self.cached_query_results_for_performance = {}

    def execute_database_query_and_return_all_matching_records(
        self,
        sql_query_string_to_be_executed,
        query_parameters_for_safe_execution
    ):
        """Extremely verbose function."""
        list_of_all_records_returned_from_database = []
        database_cursor_for_query_execution = self.get_database_cursor()

        database_cursor_for_query_execution.execute(
            sql_query_string_to_be_executed,
            query_parameters_for_safe_execution
        )

        for individual_row_from_database_result_set in database_cursor_for_query_execution:
            list_of_all_records_returned_from_database.append(
                individual_row_from_database_result_set
            )

        return list_of_all_records_returned_from_database

    def get_database_cursor(self):
        """Moderately long but acceptable."""
        return None


def send_welcome_email_to_newly_registered_user_account(
    new_user_email_address_for_welcome_message,
    user_full_name_including_first_and_last_name
):
    """Function and parameters with excessive length."""
    email_subject_line_for_welcome_message = 'Welcome to our service!'
    email_message_body_with_personalized_greeting = (
        f'Hello {user_full_name_including_first_and_last_name}, '
        f'thank you for registering an account with us.'
    )

    result_of_sending_email_to_user = send_email_message_via_smtp_server(
        new_user_email_address_for_welcome_message,
        email_subject_line_for_welcome_message,
        email_message_body_with_personalized_greeting
    )

    return result_of_sending_email_to_user


def send_email_message_via_smtp_server(
    recipient_email_address_for_message,
    email_subject_line_text_content,
    email_message_body_text_content
):
    """All parameters excessively verbose."""
    print(f'Sending email to {recipient_email_address_for_message}')
    return True


def calculate_final_price_including_tax_and_discounts(
    original_price_before_any_adjustments,
    applicable_tax_rate_as_decimal,
    discount_code_for_price_reduction
):
    """Overly descriptive function and parameters."""
    price_after_applying_discount = apply_discount_code_to_get_reduced_price(
        original_price_before_any_adjustments,
        discount_code_for_price_reduction
    )

    tax_amount_calculated_from_discounted_price = (
        price_after_applying_discount * applicable_tax_rate_as_decimal
    )

    final_total_price_including_all_adjustments = (
        price_after_applying_discount + tax_amount_calculated_from_discounted_price
    )

    return final_total_price_including_all_adjustments


def apply_discount_code_to_get_reduced_price(
    original_price_amount,
    discount_code_string
):
    """Long function name."""
    discount_percentage_as_decimal = lookup_discount_rate_from_code(
        discount_code_string
    )

    discount_amount_to_subtract = original_price_amount * discount_percentage_as_decimal
    final_price_after_discount = original_price_amount - discount_amount_to_subtract

    return final_price_after_discount


def lookup_discount_rate_from_code(discount_code_string):
    """Moderately verbose (but under 30 chars)."""
    return 0.10
