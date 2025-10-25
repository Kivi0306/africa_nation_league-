# Africa Nations League Application

This project simulates the Africa Nations League, including tournament drawings, match simulations, and overall competition management.

## Project Structure

```
africa-nations-league
├── src
│   ├── main.py                # Entry point of the application
│   └── anl
│       ├── __init__.py        # Package marker
│       ├── cli
│       │   └── menu.py        # User interface and menu options
│       ├── models
│       │   ├── team.py        # Team representation
│       │   ├── match.py       # Match simulation
│       │   └── tournament.py   # Tournament management
│       ├── services
│       │   ├── draw.py        # Team drawing functions
│       │   ├── simulation.py   # Match and tournament simulation
│       │   └── history.py      # Tournament history management
│       ├── utils
│       │   ├── probability.py  # Probability calculations
│       │   ├── bracket.py      # Tournament bracket generation
│       │   └── io.py          # Input and output utilities
│       └── storage
│           └── history.json    # Tournament history storage
├── tests
│   ├── test_probability.py     # Unit tests for probability functions
│   ├── test_simulation.py      # Unit tests for simulation functions
│   └── test_tournament.py      # Unit tests for Tournament class
├── pyproject.toml              # Project configuration
├── requirements.txt            # Required Python packages
├── .gitignore                  # Files to ignore in version control
└── README.md                   # Project documentation
```

## Setup Instructions

1. Clone the repository:
   ```
   git clone <repository-url>
   cd africa-nations-league
   ```

2. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

3. Run the application:
   ```
   python src/main.py
   ```

## Usage Guidelines

- Upon running the application, you will be presented with a menu to navigate through various options such as drawing teams, simulating matches, and viewing tournament history.
- Follow the on-screen instructions to interact with the application.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.