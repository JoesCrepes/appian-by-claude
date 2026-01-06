# KPI Dashboard Pattern

## Overview
A dashboard layout for displaying key performance indicators with supporting charts and metrics. This pattern is ideal for executive dashboards, team metrics, and performance monitoring interfaces.

## Design Constraints
- Maximum of 4 KPI cards per row for readability on desktop
- Minimum of 2 cards per row on tablet/mobile (responsive)
- Card heights must accommodate chart rendering (minimum 200px)
- Responsive breakpoints at MEDIUM pane width
- Use consistent color scheme for related metrics

## SAIL Structure
```
a!columnsLayout (outer container)
└── column (width: AUTO)
    └── columnsLayout (inner, for KPI cards)
        └── column (foreach KPI, width: AUTO)
            └── cardLayout
                └── columnLayout (internal structure)
                    ├── richTextDisplayField (KPI value)
                    ├── richTextDisplayField (KPI label)
                    └── chart component (trend visualization)
```

## Configuration Options
- **Number of KPIs**: 2-8 recommended (4 optimal for desktop)
- **Chart type per KPI**: line, bar, gauge, or area
- **Color scheme**: status-based (success/warning/danger) or neutral
- **Refresh behavior**: real-time vs. static data
- **Comparison values**: show vs. previous period, target, etc.

## Usage Guidelines

### When to use:
- Executive dashboards showing business metrics
- Team performance monitoring
- Process/workflow health monitoring
- Real-time operational dashboards

### When NOT to use:
- Detailed data analysis (use data grid instead)
- Single metric display (use metric card pattern)
- Form-based interfaces (use form patterns)

## Visual Layout

```
┌─────────────┬─────────────┬─────────────┬─────────────┐
│   KPI #1    │   KPI #2    │   KPI #3    │   KPI #4    │
│   $125K     │    87%      │    1,234    │    42       │
│   Revenue   │  Completion │   Orders    │   Issues    │
│   ▲ Chart   │   ▲ Chart   │   ▲ Chart   │   ▲ Chart   │
└─────────────┴─────────────┴─────────────┴─────────────┘
```

## Sample SAIL Code

```sail
a!columnsLayout(
  columns: {
    a!columnLayout(
      contents: {
        /* KPI Cards Row */
        a!columnsLayout(
          columns: {
            /* Revenue KPI */
            a!columnLayout(
              contents: {
                a!cardLayout(
                  contents: {
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "$125,450",
                          size: "LARGE",
                          style: "STRONG"
                        )
                      }
                    ),
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "Revenue This Month",
                          size: "SMALL",
                          color: "SECONDARY"
                        )
                      }
                    ),
                    a!lineChartField(
                      categories: {"Week 1", "Week 2", "Week 3", "Week 4"},
                      series: {
                        a!chartSeries(
                          label: "Revenue",
                          data: {95000, 102000, 118000, 125450},
                          color: "ACCENT"
                        )
                      },
                      showLegend: false,
                      height: "SHORT"
                    )
                  },
                  height: "AUTO",
                  marginBelow: "STANDARD"
                )
              },
              width: "AUTO"
            ),
            /* Completion Rate KPI */
            a!columnLayout(
              contents: {
                a!cardLayout(
                  contents: {
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "87%",
                          size: "LARGE",
                          style: "STRONG",
                          color: "POSITIVE"
                        )
                      }
                    ),
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "Completion Rate",
                          size: "SMALL",
                          color: "SECONDARY"
                        )
                      }
                    ),
                    a!gaugeField(
                      percentage: 87,
                      primaryText: "Target: 85%",
                      height: "SHORT",
                      color: "POSITIVE"
                    )
                  },
                  height: "AUTO",
                  marginBelow: "STANDARD"
                )
              },
              width: "AUTO"
            ),
            /* Orders KPI */
            a!columnLayout(
              contents: {
                a!cardLayout(
                  contents: {
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "1,234",
                          size: "LARGE",
                          style: "STRONG"
                        )
                      }
                    ),
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "Orders Processed",
                          size: "SMALL",
                          color: "SECONDARY"
                        )
                      }
                    ),
                    a!barChartField(
                      categories: {"Mon", "Tue", "Wed", "Thu", "Fri"},
                      series: {
                        a!chartSeries(
                          label: "Orders",
                          data: {234, 267, 245, 256, 232}
                        )
                      },
                      showLegend: false,
                      height: "SHORT"
                    )
                  },
                  height: "AUTO",
                  marginBelow: "STANDARD"
                )
              },
              width: "AUTO"
            ),
            /* Issues KPI */
            a!columnLayout(
              contents: {
                a!cardLayout(
                  contents: {
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "42",
                          size: "LARGE",
                          style: "STRONG",
                          color: if(42 > 50, "NEGATIVE", "STANDARD")
                        )
                      }
                    ),
                    a!richTextDisplayField(
                      value: {
                        a!richTextItem(
                          text: "Open Issues",
                          size: "SMALL",
                          color: "SECONDARY"
                        )
                      }
                    ),
                    a!areaChartField(
                      categories: {"Week 1", "Week 2", "Week 3", "Week 4"},
                      series: {
                        a!chartSeries(
                          label: "Issues",
                          data: {67, 54, 48, 42},
                          color: "NEGATIVE"
                        )
                      },
                      showLegend: false,
                      height: "SHORT"
                    )
                  },
                  height: "AUTO",
                  marginBelow: "STANDARD"
                )
              },
              width: "AUTO"
            )
          }
        )
      }
    )
  }
)
```

## Related Patterns
- **Analytics Dashboard** - More detailed charts and data analysis
- **Metric Card** - Individual metric display
- **Data Grid** - Detailed data tables below KPIs

## Best Practices
1. Keep KPI labels concise (2-4 words)
2. Use appropriate colors for status (green=positive, red=negative)
3. Show trend direction when possible (up/down arrows)
4. Include comparison context ("vs. last month", "target: X")
5. Consider refresh frequency based on data volatility
6. Ensure charts are readable at reduced sizes
7. Test responsive behavior on different screen sizes

## Accessibility Considerations
- Ensure color is not the only indicator of status
- Provide text alternatives for charts
- Use sufficient color contrast for values
- Make interactive elements keyboard accessible
