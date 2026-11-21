# anova_oneway_simple.R
# Simplest one-way ANOVA: compares the means of several groups.
# Run in R or RStudio:  source("anova_oneway_simple.R")

# 1. Get the data: one line of numbers per group
k <- as.integer(readline("How many groups? "))
if (is.na(k) || k < 2) stop("Enter at least 2 groups.")

values <- c()
groups <- c()
for (g in 1:k) {
  x <- scan(text = gsub(",", " ", readline(paste0("Values of group ", g, ": "))), quiet = TRUE)
  values <- c(values, x)
  groups <- c(groups, rep(paste("Group", g), length(x)))
}
group <- factor(groups, levels = unique(groups))

# 2. Compute the ANOVA and the Tukey post-hoc comparisons
fit <- aov(values ~ group)
print(summary(fit))
print(TukeyHSD(fit))

p <- summary(fit)[[1]]$`Pr(>F)`[1]
if (p < 0.05) cat("Significant difference between the groups (p < 0.05)\n") else cat("No significant difference (p >= 0.05)\n")

# 3. Plot: box plot of each group with the group means in red
boxplot(values ~ group, col = "lightblue", xlab = "Group", ylab = "Value")
points(1:k, tapply(values, group, mean), pch = 23, bg = "red", cex = 1.5)
