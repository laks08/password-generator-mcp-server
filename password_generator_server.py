#!/usr/bin/env python3
"""
Simple Password Generator MCP Server - Generate secure passwords, passphrases, and tokens
"""
import os
import sys
import logging
import secrets
import string
import re
from datetime import datetime, timezone
from mcp.server.fastmcp import FastMCP

# Configure logging to stderr
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stderr
)
logger = logging.getLogger("password-generator-server")

# Initialize MCP server - NO PROMPT PARAMETER!
mcp = FastMCP("password-generator")

# === UTILITY FUNCTIONS ===

def get_character_sets():
    """Get available character sets for password generation"""
    return {
        'lowercase': string.ascii_lowercase,
        'uppercase': string.ascii_uppercase,
        'digits': string.digits,
        'symbols': '!@#$%^&*()_+-=[]{}|;:,.<>?',
        'safe_symbols': '!@#$%^&*_+-=',
        'all_symbols': string.punctuation
    }

def get_word_list():
    """Get common words for passphrase generation"""
    return [
        'apple', 'brave', 'cloud', 'dance', 'eagle', 'flame', 'grace', 'happy',
        'island', 'jungle', 'knight', 'light', 'magic', 'noble', 'ocean', 'peace',
        'quiet', 'river', 'storm', 'trust', 'unity', 'voice', 'water', 'youth',
        'zebra', 'anchor', 'bridge', 'castle', 'dream', 'energy', 'forest', 'garden',
        'harbor', 'impact', 'journey', 'kindness', 'legend', 'mountain', 'nature', 'orbit',
        'planet', 'quest', 'rainbow', 'sunset', 'thunder', 'universe', 'victory', 'wisdom'
    ]

def calculate_password_strength(password):
    """Calculate password strength and return score with feedback"""
    score = 0
    feedback = []

    # Length scoring
    length = len(password)
    if length >= 12:
        score += 25
    elif length >= 8:
        score += 15
        feedback.append("Consider using 12+ characters")
    else:
        score += 5
        feedback.append("Too short - use at least 8 characters")

    # Character variety
    has_lower = bool(re.search(r'[a-z]', password))
    has_upper = bool(re.search(r'[A-Z]', password))
    has_digit = bool(re.search(r'\d', password))
    has_symbol = bool(re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password))

    variety_score = sum([has_lower, has_upper, has_digit, has_symbol])
    score += variety_score * 15

    if variety_score < 3:
        feedback.append("Add more character types (uppercase, lowercase, numbers, symbols)")

    # Pattern detection
    if re.search(r'(.)\1{2,}', password):
        score -= 10
        feedback.append("Avoid repeating characters")

    if re.search(r'(012|123|234|345|456|567|678|789|890|abc|bcd|cde)', password.lower()):
        score -= 15
        feedback.append("Avoid sequential patterns")

    # Common patterns
    common_patterns = ['password', '123456', 'qwerty', 'admin', 'login']
    if any(pattern in password.lower() for pattern in common_patterns):
        score -= 20
        feedback.append("Avoid common words and patterns")

    # Determine strength level
    if score >= 80:
        strength = "Very Strong 🔒"
    elif score >= 60:
        strength = "Strong 💪"
    elif score >= 40:
        strength = "Moderate ⚠️"
    elif score >= 20:
        strength = "Weak 😬"
    else:
        strength = "Very Weak 💀"

    return score, strength, feedback

# === MCP TOOLS ===

@mcp.tool()
async def generate_password(length: str = "12", include_symbols: str = "true", exclude_ambiguous: str = "false") -> str:
    """Generate a secure random password with customizable options."""
    logger.info(f"Generating password with length: {length}")

    try:
        # Parse parameters
        pwd_length = int(length) if length.strip() else 12
        use_symbols = include_symbols.lower() in ['true', 'yes', '1']
        exclude_ambig = exclude_ambiguous.lower() in ['true', 'yes', '1']

        if pwd_length < 4:
            return "❌ Error: Password length must be at least 4 characters"
        if pwd_length > 128:
            return "❌ Error: Password length cannot exceed 128 characters"

        # Build character set
        chars = string.ascii_letters + string.digits
        if use_symbols:
            chars += '!@#$%^&*()_+-=[]{}|;:,.<>?'

        # Exclude ambiguous characters if requested
        if exclude_ambig:
            ambiguous = '0O1lI|'
            chars = ''.join(c for c in chars if c not in ambiguous)

        # Generate password ensuring at least one from each category
        password = []

        # Ensure at least one lowercase
        password.append(secrets.choice(string.ascii_lowercase))

        # Ensure at least one uppercase
        password.append(secrets.choice(string.ascii_uppercase))

        # Ensure at least one digit
        password.append(secrets.choice(string.digits))

        # Ensure at least one symbol if requested
        if use_symbols:
            symbols = '!@#$%^&*()_+-=[]{}|;:,.<>?'
            if exclude_ambig:
                symbols = ''.join(c for c in symbols if c not in '|')
            password.append(secrets.choice(symbols))

        # Fill remaining length with random characters
        remaining_length = pwd_length - len(password)
        for _ in range(remaining_length):
            password.append(secrets.choice(chars))

        # Shuffle the password
        secrets.SystemRandom().shuffle(password)
        final_password = ''.join(password)

        # Calculate strength
        score, strength, _ = calculate_password_strength(final_password)

        return f"🔐 **Generated Password**: `{final_password}`\n\n📊 **Strength**: {strength} ({score}/100)\n🔢 **Length**: {len(final_password)} characters\n⚙️ **Settings**: Symbols: {'✅' if use_symbols else '❌'}, Exclude ambiguous: {'✅' if exclude_ambig else '❌'}"

    except ValueError:
        return f"❌ Error: Invalid length '{length}'. Please use a number."
    except Exception as e:
        logger.error(f"Error generating password: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def generate_passphrase(word_count: str = "4", separator: str = "-", capitalize: str = "true") -> str:
    """Generate a memorable passphrase using random words."""
    logger.info(f"Generating passphrase with {word_count} words")

    try:
        # Parse parameters
        num_words = int(word_count) if word_count.strip() else 4
        sep = separator if separator.strip() else "-"
        should_capitalize = capitalize.lower() in ['true', 'yes', '1']

        if num_words < 2:
            return "❌ Error: Passphrase must have at least 2 words"
        if num_words > 10:
            return "❌ Error: Passphrase cannot exceed 10 words"

        # Get word list and select random words
        words = get_word_list()
        selected_words = [secrets.choice(words) for _ in range(num_words)]

        # Apply capitalization
        if should_capitalize:
            selected_words = [word.capitalize() for word in selected_words]

        # Add random numbers to increase entropy
        numbers = [str(secrets.randbelow(100)) for _ in range(2)]

        # Create passphrase
        passphrase = sep.join(selected_words + numbers)

        # Calculate approximate entropy
        entropy = len(words) ** num_words * 100  # Rough calculation
        entropy_bits = entropy.bit_length()

        return f"🔤 **Generated Passphrase**: `{passphrase}`\n\n📊 **Entropy**: ~{entropy_bits} bits\n🔢 **Length**: {len(passphrase)} characters\n📝 **Words**: {num_words} + 2 numbers\n⚙️ **Settings**: Separator: '{sep}', Capitalized: {'✅' if should_capitalize else '❌'}"

    except ValueError:
        return f"❌ Error: Invalid word count '{word_count}'. Please use a number."
    except Exception as e:
        logger.error(f"Error generating passphrase: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def check_password_strength(password: str = "") -> str:
    """Analyze password strength and provide detailed feedback."""
    logger.info("Checking password strength")

    if not password.strip():
        return "❌ Error: Please provide a password to analyze"

    try:
        score, strength, feedback = calculate_password_strength(password)

        # Additional analysis
        length = len(password)
        has_lower = bool(re.search(r'[a-z]', password))
        has_upper = bool(re.search(r'[A-Z]', password))
        has_digit = bool(re.search(r'\d', password))
        has_symbol = bool(re.search(r'[!@#$%^&*()_+\-=\[\]{}|;:,.<>?]', password))

        char_types = []
        if has_lower: char_types.append("lowercase")
        if has_upper: char_types.append("uppercase")
        if has_digit: char_types.append("numbers")
        if has_symbol: char_types.append("symbols")

        result = f"🔍 **Password Strength Analysis**\n\n"
        result += f"📊 **Overall Score**: {score}/100\n"
        result += f"💪 **Strength Level**: {strength}\n"
        result += f"📏 **Length**: {length} characters\n"
        result += f"🔤 **Character Types**: {', '.join(char_types) if char_types else 'None detected'}\n\n"

        if feedback:
            result += "💡 **Recommendations**:\n"
            for tip in feedback:
                result += f"• {tip}\n"
        else:
            result += "✅ **Excellent password! No improvements needed.**\n"

        # Time to crack estimate (very rough)
        if score >= 80:
            crack_time = "Centuries+"
        elif score >= 60:
            crack_time = "Years to decades"
        elif score >= 40:
            crack_time = "Months to years"
        elif score >= 20:
            crack_time = "Days to months"
        else:
            crack_time = "Minutes to days"

        result += f"\n⏱️ **Estimated crack time**: {crack_time}"

        return result

    except Exception as e:
        logger.error(f"Error checking password strength: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def generate_api_key(length: str = "32", format_type: str = "hex") -> str:
    """Generate a secure API key or token."""
    logger.info(f"Generating API key with format: {format_type}")

    try:
        # Parse parameters
        key_length = int(length) if length.strip() else 32
        fmt = format_type.lower() if format_type.strip() else "hex"

        if key_length < 16:
            return "❌ Error: API key length must be at least 16 characters"
        if key_length > 128:
            return "❌ Error: API key length cannot exceed 128 characters"

        if fmt == "hex":
            # Generate hexadecimal key
            api_key = secrets.token_hex(key_length // 2)
        elif fmt == "base64":
            # Generate base64 key
            api_key = secrets.token_urlsafe(key_length)[:key_length]
        elif fmt == "alphanumeric":
            # Generate alphanumeric key
            chars = string.ascii_letters + string.digits
            api_key = ''.join(secrets.choice(chars) for _ in range(key_length))
        else:
            return f"❌ Error: Invalid format '{format_type}'. Use 'hex', 'base64', or 'alphanumeric'"

        # Calculate entropy
        if fmt == "hex":
            entropy_bits = key_length * 4  # 4 bits per hex character
        elif fmt == "base64":
            entropy_bits = len(api_key) * 6  # ~6 bits per base64 character
        else:  # alphanumeric
            entropy_bits = len(api_key) * 5.95  # ~5.95 bits per alphanumeric character

        return f"🔑 **Generated API Key**: `{api_key}`\n\n📊 **Format**: {fmt.upper()}\n🔢 **Length**: {len(api_key)} characters\n⚡ **Entropy**: ~{int(entropy_bits)} bits\n🔒 **Security**: Cryptographically secure"

    except ValueError:
        return f"❌ Error: Invalid length '{length}'. Please use a number."
    except Exception as e:
        logger.error(f"Error generating API key: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def generate_pin(length: str = "4", allow_repeats: str = "false") -> str:
    """Generate a secure numeric PIN."""
    logger.info(f"Generating PIN with length: {length}")

    try:
        # Parse parameters
        pin_length = int(length) if length.strip() else 4
        repeats_allowed = allow_repeats.lower() in ['true', 'yes', '1']

        if pin_length < 3:
            return "❌ Error: PIN length must be at least 3 digits"
        if pin_length > 12:
            return "❌ Error: PIN length cannot exceed 12 digits"

        if not repeats_allowed and pin_length > 10:
            return "❌ Error: Cannot generate PIN longer than 10 digits without repeating digits"

        if repeats_allowed:
            # Generate PIN with possible repeating digits
            pin = ''.join(secrets.choice(string.digits) for _ in range(pin_length))
        else:
            # Generate PIN without repeating digits
            available_digits = list(string.digits)
            pin_digits = []

            for _ in range(pin_length):
                if not available_digits:
                    return "❌ Error: Cannot generate PIN without repeating digits"

                digit = secrets.choice(available_digits)
                pin_digits.append(digit)
                available_digits.remove(digit)

            pin = ''.join(pin_digits)

        # Calculate security info
        if repeats_allowed:
            combinations = 10 ** pin_length
        else:
            combinations = 1
            for i in range(pin_length):
                combinations *= (10 - i)

        return f"🔢 **Generated PIN**: `{pin}`\n\n📏 **Length**: {pin_length} digits\n🔄 **Repeats**: {'Allowed' if repeats_allowed else 'Not allowed'}\n🎯 **Combinations**: {combinations:,}\n🔒 **Security**: {'High' if combinations > 100000 else 'Medium' if combinations > 10000 else 'Low'}"

    except ValueError:
        return f"❌ Error: Invalid length '{length}'. Please use a number."
    except Exception as e:
        logger.error(f"Error generating PIN: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def generate_batch_passwords(count: str = "5", length: str = "12", password_type: str = "mixed") -> str:
    """Generate multiple passwords at once."""
    logger.info(f"Generating batch of {count} passwords")

    try:
        # Parse parameters
        num_passwords = int(count) if count.strip() else 5
        pwd_length = int(length) if length.strip() else 12
        pwd_type = password_type.lower() if password_type.strip() else "mixed"

        if num_passwords < 1:
            return "❌ Error: Must generate at least 1 password"
        if num_passwords > 20:
            return "❌ Error: Cannot generate more than 20 passwords at once"
        if pwd_length < 6:
            return "❌ Error: Password length must be at least 6 characters"
        if pwd_length > 64:
            return "❌ Error: Password length cannot exceed 64 characters"

        passwords = []

        for i in range(num_passwords):
            if pwd_type == "alphanumeric":
                chars = string.ascii_letters + string.digits
            elif pwd_type == "symbols":
                chars = string.ascii_letters + string.digits + '!@#$%^&*()_+-='
            elif pwd_type == "mixed":
                chars = string.ascii_letters + string.digits + '!@#$%^&*()_+-=[]{}|;:,.<>?'
            else:
                return f"❌ Error: Invalid type '{password_type}'. Use 'alphanumeric', 'symbols', or 'mixed'"

            # Generate password with guaranteed character variety
            password = []
            password.append(secrets.choice(string.ascii_lowercase))
            password.append(secrets.choice(string.ascii_uppercase))
            password.append(secrets.choice(string.digits))

            if pwd_type in ['symbols', 'mixed']:
                password.append(secrets.choice('!@#$%^&*()_+-='))

            # Fill remaining length
            remaining = pwd_length - len(password)
            for _ in range(remaining):
                password.append(secrets.choice(chars))

            # Shuffle and add to list
            secrets.SystemRandom().shuffle(password)
            passwords.append(''.join(password))

        result = f"🔐 **Generated {num_passwords} Passwords** ({pwd_type.title()} type)\n\n"

        for i, pwd in enumerate(passwords, 1):
            score, strength, _ = calculate_password_strength(pwd)
            result += f"**{i}.** `{pwd}` - {strength}\n"

        result += f"\n📊 **Batch Info**:\n"
        result += f"• Length: {pwd_length} characters each\n"
        result += f"• Type: {pwd_type.title()}\n"
        result += f"• Total entropy: High (cryptographically secure)\n"

        return result

    except ValueError as e:
        return f"❌ Error: Invalid parameter. Please check your inputs."
    except Exception as e:
        logger.error(f"Error generating batch passwords: {e}")
        return f"❌ Error: {str(e)}"

@mcp.tool()
async def generate_secure_phrase(theme: str = "random", include_numbers: str = "true") -> str:
    """Generate a secure phrase based on a theme for easy memorization."""
    logger.info(f"Generating secure phrase with theme: {theme}")

    try:
        add_numbers = include_numbers.lower() in ['true', 'yes', '1']

        # Theme-based word lists
        themes = {
            'nature': ['forest', 'mountain', 'river', 'ocean', 'sunset', 'storm', 'rainbow', 'thunder'],
            'space': ['galaxy', 'planet', 'comet', 'nebula', 'asteroid', 'cosmos', 'orbit', 'stellar'],
            'adventure': ['quest', 'journey', 'treasure', 'explorer', 'compass', 'map', 'discovery', 'voyage'],
            'tech': ['quantum', 'digital', 'cyber', 'neural', 'matrix', 'algorithm', 'protocol', 'system'],
            'random': get_word_list()
        }

        selected_theme = theme.lower() if theme.strip() else 'random'

        if selected_theme not in themes:
            return f"❌ Error: Invalid theme '{theme}'. Use: nature, space, adventure, tech, or random"

        # Select words from theme
        word_list = themes[selected_theme]
        selected_words = [secrets.choice(word_list) for _ in range(3)]

        # Capitalize words
        phrase_words = [word.capitalize() for word in selected_words]

        # Add numbers and symbols for security
        if add_numbers:
            phrase_words.append(str(secrets.randbelow(1000)).zfill(3))

        # Add a symbol
        symbols = ['!', '@', '#', '$', '%', '^', '&', '*']
        phrase_words.append(secrets.choice(symbols))

        # Create final phrase
        secure_phrase = ''.join(phrase_words)

        # Calculate strength
        score, strength, _ = calculate_password_strength(secure_phrase)

        result = f"🎭 **Generated Secure Phrase**: `{secure_phrase}`\n\n"
        result += f"🎨 **Theme**: {selected_theme.title()}\n"
        result += f"📊 **Strength**: {strength} ({score}/100)\n"
        result += f"🔢 **Length**: {len(secure_phrase)} characters\n"
        result += f"💭 **Memorization**: {' + '.join(selected_words[:3])}"

        if add_numbers:
            result += f" + numbers + symbol"
        else:
            result += f" + symbol"

        return result

    except Exception as e:
        logger.error(f"Error generating secure phrase: {e}")
        return f"❌ Error: {str(e)}"

# === SERVER STARTUP ===
if __name__ == "__main__":
    logger.info("Starting Password Generator MCP server...")

    try:
        mcp.run(transport='stdio')
    except Exception as e:
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)