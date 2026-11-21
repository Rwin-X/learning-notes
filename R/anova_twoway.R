# anova_twoway.R
# Two-way analysis of variance with interaction: how do two factors (A and B)
# affect a numeric outcome, and does the effect of one factor depend on the other?
# Enter the values for every combination (cell) of the two factors; the ANOVA,
# effect sizes, assumption checks, post-hoc tests and plots are produced.
#
# Uses Type III sums of squares, which are correct for balanced and unbalanced data.
#
# How to run (in R or RStudio):
#   source("anova_twoway.R")

# Reads numbers separated by spaces or commas.
read_numbers <- function(prompt) {
  text <- gsub(",", " ", readline(prompt))
  tryCatch(scan(text = text, quiet = TRUE),
           error = function(e) stop("Please enter numbers only (use a dot for decimals)."))
}

ask_name <- function(prompt, default) {
  answer <- trimws(readline(prompt))
  if (answer == "") default else answer
}

ask_count <- function(prompt) {
  n <- suppressWarnings(as.integer(readline(prompt)))
  if (is.na(n) || n < 2) stop("Enter a whole number of at least 2.")
  n
}

# 1. Get the data: names of the factors and their levels
a_name <- ask_name("Name of factor A (press Enter for A): ", "A")
a_count <- ask_count(sprintf("How many levels does %s have (at least 2)? ", a_name))
a_levels <- character(a_count)
for (i in seq_len(a_count)) {
  a_levels[i] <- ask_name(sprintf("Name of level %d of %s (Enter for %s%d): ", i, a_name, a_name, i),
                          paste0(a_name, i))
}

b_name <- ask_name("Name of factor B (press Enter for B): ", "B")
if (b_name == a_name) stop("The two factors need different names.")
b_count <- ask_count(sprintf("How many levels does %s have (at least 2)? ", b_name))
b_levels <- character(b_count)
for (j in seq_len(b_count)) {
  b_levels[j] <- ask_name(sprintf("Name of level %d of %s (Enter for %s%d): ", j, b_name, b_name, j),
                          paste0(b_name, j))
}
a_levels <- make.unique(a_levels)
b_levels <- make.unique(b_levels)

# The values of every cell (each combination of a level of A and a level of B)
value <- numeric(0)
fa <- character(0)
fb <- character(0)
for (i in seq_len(a_count)) {
  for (j in seq_len(b_count)) {
    cell_values <- read_numbers(sprintf("Values for %s = %s and %s = %s: ",
                                        a_name, a_levels[i], b_name, b_levels[j]))
    if (length(cell_values) < 2) stop("Each cell needs at least 2 values.")
    value <- c(value, cell_values)
    fa <- c(fa, rep(a_levels[i], length(cell_values)))
    fb <- c(fb, rep(b_levels[j], length(cell_values)))
  }
}

# One row per observation: the value and the level of each factor.
data <- data.frame(value = value, fa = factor(fa, levels = a_levels),
                   fb = factor(fb, levels = b_levels))
cell_sizes <- table(data$fa, data$fb)
balanced <- length(unique(as.vector(cell_sizes))) == 1
if (nrow(data) <= a_count * b_count) stop("There are too few observations.")

# 2. Cell means
cat("\nMean (and standard deviation) of each cell:\n")
means <- tapply(data$value, list(data$fa, data$fb), mean)
sds <- tapply(data$value, list(data$fa, data$fb), sd)
shown <- matrix(sprintf("%.2f (%.2f)", means, sds), nrow = a_count,
                dimnames = list(a_levels, b_levels))
print(noquote(shown))
cat(sprintf("\nDesign: %s (%s)\n", if (balanced) "balanced" else "unbalanced",
            paste(sort(unique(as.vector(cell_sizes))), collapse = " to ")))
cat(sprintf("Rows are levels of %s, columns are levels of %s\n", a_name, b_name))

# 3. The two-way ANOVA with interaction (Type III sums of squares)
# Sum-to-zero contrasts are needed for correct Type III tests.
old_options <- options(contrasts = c("contr.sum", "contr.poly"))
fit <- aov(value ~ fa * fb, data = data)
type3 <- drop1(fit, scope = ~ fa + fb + fa:fb, test = "F")
options(old_options)

effect_names <- c(a_name, b_name, paste(a_name, "x", b_name))
ss_effect <- type3$`Sum of Sq`[-1]
df_effect <- type3$Df[-1]
ss_resid <- sum(residuals(fit)^2)
df_resid <- fit$df.residual
ms_resid <- ss_resid / df_resid
f_values <- (ss_effect / df_effect) / ms_resid
p_values <- pf(f_values, df_effect, df_resid, lower.tail = FALSE)
partial_eta <- ss_effect / (ss_effect + ss_resid)

anova_table <- data.frame(
  effect = c(effect_names, "Residuals"),
  df = c(df_effect, df_resid),
  sum_sq = c(ss_effect, ss_resid),
  mean_sq = c(ss_effect / df_effect, ms_resid),
  F = c(f_values, NA),
  p_value = c(p_values, NA),
  partial_eta_sq = c(partial_eta, NA)
)
cat("\nTwo-way ANOVA table (Type III):\n")
print(anova_table, digits = 4, row.names = FALSE, na.print = "")

cat("\nInterpretation:\n")
for (k in 1:3) {
  cat(sprintf("  %-22s %s (p = %.4g, partial eta-squared = %.3f)\n", effect_names[k],
              if (p_values[k] < 0.05) "significant    " else "not significant", p_values[k],
              partial_eta[k]))
}
interaction_significant <- p_values[3] < 0.05
if (interaction_significant) {
  cat("\nThe interaction is significant: the effect of one factor depends on the level of the other.\n")
  cat("Interpret the main effects with caution and look at the interaction plot and simple effects.\n")
}

# 4. Check the assumptions
cat("\nAssumption checks:\n")
shapiro <- shapiro.test(residuals(fit))
cat(sprintf("  Shapiro-Wilk (normal residuals): W = %.4f, p = %.4f\n", shapiro$statistic, shapiro$p.value))
cells <- interaction(data$fa, data$fb)
deviations <- abs(data$value - ave(data$value, cells, FUN = median))
bf <- anova(lm(deviations ~ cells))
cat(sprintf("  Brown-Forsythe (equal variances across the %d cells): F = %.3f, p = %.4f\n",
            a_count * b_count, bf$`F value`[1], bf$`Pr(>F)`[1]))
cat("  A p-value below 0.05 means that assumption is doubtful.\n")

# 5. Simple effects: tests inside each level of the other factor (uses the pooled error)
simple_effects <- function(within, across, within_levels, across_levels, across_name, within_name) {
  rows <- lapply(within_levels, function(level) {
    subset <- data[data[[within]] == level, ]
    cell_means <- tapply(subset$value, subset[[across]], mean)
    cell_n <- tapply(subset$value, subset[[across]], length)
    ss <- sum(cell_n * (cell_means - weighted.mean(cell_means, cell_n))^2)
    df1 <- length(across_levels) - 1
    f <- (ss / df1) / ms_resid
    data.frame(level = level, df1 = df1, df2 = df_resid, F = f,
               p_value = pf(f, df1, df_resid, lower.tail = FALSE))
  })
  table <- do.call(rbind, rows)
  names(table)[1] <- within_name
  cat(sprintf("\nSimple effects of %s within each level of %s:\n", across_name, within_name))
  print(table, digits = 4, row.names = FALSE)
}
if (interaction_significant) {
  simple_effects("fa", "fb", a_levels, b_levels, b_name, a_name)
  simple_effects("fb", "fa", b_levels, a_levels, a_name, b_name)
}

# 6. Post-hoc comparisons for significant main effects with 3 or more levels
for (which_factor in c("fa", "fb")) {
  index <- if (which_factor == "fa") 1 else 2
  levels_count <- if (which_factor == "fa") a_count else b_count
  if (p_values[index] < 0.05 && levels_count >= 3) {
    cat(sprintf("\nTukey HSD comparisons for %s (95%% family-wise confidence):\n", effect_names[index]))
    if (!balanced) cat("(the design is unbalanced, so these are approximate)\n")
    print(round(TukeyHSD(fit, which = which_factor)[[which_factor]], 4))
  }
}

# 7. Plots: interaction plot with standard errors (left) and residual normality (right)
standard_errors <- sds / sqrt(cell_sizes)
colors <- c("#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e", "#e6ab02", "#a6761d", "#666666")
colors <- rep_len(colors, b_count)

# Extra space above the lines for the legend, and a little space at the sides.
value_range <- range(means - standard_errors, means + standard_errors)
y_limits <- c(value_range[1], value_range[2] + 0.22 * diff(value_range))

old_par <- par(mfrow = c(1, 2))
matplot(seq_len(a_count), means, type = "b", pch = 19, lty = 1, lwd = 2, col = colors, xaxt = "n",
        xlab = a_name, ylab = "Mean value", xlim = c(0.7, a_count + 0.3), ylim = y_limits,
        main = "Interaction plot (mean +/- SE)")
axis(1, at = seq_len(a_count), labels = a_levels)
for (j in seq_len(b_count)) {
  arrows(seq_len(a_count), means[, j] - standard_errors[, j],
         seq_len(a_count), means[, j] + standard_errors[, j],
         angle = 90, code = 3, length = 0.05, col = colors[j])
}
legend("top", legend = b_levels, col = colors, pch = 19, lty = 1, title = b_name,
       horiz = TRUE, bty = "n")
grid()

qqnorm(residuals(fit), pch = 19, col = "steelblue", main = "Normal Q-Q plot of residuals")
qqline(residuals(fit), col = "red", lwd = 2)
par(old_par)
