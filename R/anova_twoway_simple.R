# anova_twoway_simple.R
# Simplest two-way ANOVA with interaction: factors A and B, one numeric outcome.
# Best for groups of equal size (for unequal sizes use anova_twoway.R).
# Run in R or RStudio:  source("anova_twoway_simple.R")

# 1. Get the data: one line of numbers for every combination of A and B
na <- as.integer(readline("Number of levels of factor A? "))
nb <- as.integer(readline("Number of levels of factor B? "))
if (is.na(na) || is.na(nb) || na < 2 || nb < 2) stop("Each factor needs at least 2 levels.")

value <- c()
A <- c()
B <- c()
for (i in 1:na) {
  for (j in 1:nb) {
    x <- scan(text = gsub(",", " ", readline(paste0("Values for A", i, " and B", j, ": "))), quiet = TRUE)
    value <- c(value, x)
    A <- c(A, rep(paste0("A", i), length(x)))
    B <- c(B, rep(paste0("B", j), length(x)))
  }
}
A <- factor(A)
B <- factor(B)

# 2. Compute the ANOVA: A, B and their interaction (A * B)
fit <- aov(value ~ A * B)
print(summary(fit))

# 3. Plot: mean of every combination (parallel lines = no interaction)
interaction.plot(A, B, value, type = "b", pch = 19, lwd = 2, col = 1:nb,
                 xlab = "Factor A", ylab = "Mean of value", trace.label = "Factor B")
