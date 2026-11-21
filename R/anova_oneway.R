# anova_oneway.R
# One-way analysis of variance (ANOVA): do the means of several groups differ?
# Enter the values of each group, then the ANOVA, assumption checks, post-hoc
# comparisons and plots are produced.
#
# How to run (in R or RStudio):
#   source("anova_oneway.R")

# Reads numbers separated by spaces or commas.
read_numbers <- function(prompt) {
  text <- gsub(",", " ", readline(prompt))
  tryCatch(scan(text = text, quiet = TRUE),
           error = function(e) stop("Please enter numbers only (use a dot for decimals)."))
}

# 1. Get the data
k <- suppressWarnings(as.integer(readline("How many groups (at least 2)? ")))
if (is.na(k) || k < 2) stop("Enter a whole number of at least 2.")

group_names <- character(k)
group_values <- vector("list", k)
for (g in seq_len(k)) {
  name <- trimws(readline(sprintf("Name of group %d (press Enter for G%d): ", g, g)))
  group_names[g] <- if (name == "") paste0("G", g) else name
  group_values[[g]] <- read_numbers(sprintf("Values of group %s: ", group_names[g]))
}
group_names <- make.unique(group_names)

# 2. Check the data
if (any(lengths(group_values) < 2)) stop("Each group needs at least 2 values.")
if (sum(lengths(group_values)) <= k) stop("There are too few observations for this many groups.")

# One column of values and one column saying which group each value belongs to.
data <- data.frame(value = unlist(group_values),
                   group = factor(rep(group_names, lengths(group_values)), levels = group_names))

within_sd <- tapply(data$value, data$group, sd)
if (all(within_sd == 0)) stop("There is no variation inside the groups, so ANOVA cannot be computed.")

# 3. Descriptive statistics of each group
cat("\nGroup summary:\n")
summary_table <- data.frame(n = as.vector(table(data$group)),
                            mean = as.vector(tapply(data$value, data$group, mean)),
                            sd = as.vector(within_sd),
                            row.names = group_names)
print(round(summary_table, 3))

# 4. The ANOVA
# "value ~ group" means: value as a function of group.
fit <- aov(value ~ group, data = data)
anova_table <- summary(fit)[[1]]
cat("\nOne-way ANOVA table:\n")
print(summary(fit))

f_value <- anova_table$`F value`[1]
p_value <- anova_table$`Pr(>F)`[1]
ss_between <- anova_table$`Sum Sq`[1]
ss_total <- sum(anova_table$`Sum Sq`)
eta_squared <- ss_between / ss_total
cat(sprintf("\nF = %.3f, p = %.4g\n", f_value, p_value))
cat(sprintf("Eta-squared = %.3f (share of the variation in the values explained by the groups)\n",
            eta_squared))
if (p_value < 0.05) {
  cat("Result: at least one group mean differs from the others (p < 0.05).\n")
} else {
  cat("Result: no significant difference between the group means (p >= 0.05).\n")
}

# 5. Check the assumptions
# Normal residuals and equal variances in all groups.
cat("\nAssumption checks:\n")
shapiro <- shapiro.test(residuals(fit))
cat(sprintf("  Shapiro-Wilk (normal residuals): W = %.4f, p = %.4f\n", shapiro$statistic, shapiro$p.value))

# Brown-Forsythe test: ANOVA on the absolute deviations from each group's median.
deviations <- abs(data$value - ave(data$value, data$group, FUN = median))
bf <- anova(lm(deviations ~ data$group))
cat(sprintf("  Brown-Forsythe (equal variances): F = %.3f, p = %.4f\n",
            bf$`F value`[1], bf$`Pr(>F)`[1]))
cat("  A p-value below 0.05 means that assumption is doubtful.\n")

# Alternatives that do not need all the assumptions.
welch <- oneway.test(value ~ group, data = data, var.equal = FALSE)
kruskal <- kruskal.test(value ~ group, data = data)
cat("\nRobust alternatives:\n")
cat(sprintf("  Welch ANOVA (unequal variances): F = %.3f, p = %.4g\n", welch$statistic, welch$p.value))
cat(sprintf("  Kruskal-Wallis (no normality needed): chi-square = %.3f, p = %.4g\n",
            kruskal$statistic, kruskal$p.value))

# 6. Post-hoc comparisons: which pairs of groups differ?
if (k >= 3 && p_value < 0.05) {
  cat("\nTukey HSD post-hoc comparisons (95% family-wise confidence):\n")
  tukey <- TukeyHSD(fit)
  print(round(tukey$group, 4))
} else if (k >= 3) {
  cat("\nThe ANOVA is not significant, so post-hoc comparisons are not needed.\n")
}

# 7. Plots: the data by group (left) and a normality check of the residuals (right).
old_par <- par(mfrow = c(1, 2))
boxplot(value ~ group, data = data, col = "lightblue", outline = FALSE,
        xlab = "Group", ylab = "Value",
        main = sprintf("ANOVA: F = %.2f, p = %.4g", f_value, p_value))
stripchart(value ~ group, data = data, vertical = TRUE, method = "jitter",
           pch = 19, col = "gray30", add = TRUE)
points(seq_len(k), summary_table$mean, pch = 23, bg = "red", cex = 1.6)
legend("topright", legend = "Group mean", pch = 23, pt.bg = "red", bty = "n")

qqnorm(residuals(fit), pch = 19, col = "steelblue", main = "Normal Q-Q plot of residuals")
qqline(residuals(fit), col = "red", lwd = 2)
par(old_par)
