from src.utils.config import Config

# Load configuration
config = Config()

# Create required directories
config.ensure_directories()

# Print configuration summary
print("Configuration loaded successfully!")
print("\nConfiguration Summary:")
for key, value in config.get_config_summary().items():
    print(f"  {key}: {value}")

print(f"\nOpenAI Model: {config.openai_model}")
print(f"Email Sender: {config.email_sender}")
print(f"Log Level: {config.log_level}")
print(f"Timezone: {config.timezone}")