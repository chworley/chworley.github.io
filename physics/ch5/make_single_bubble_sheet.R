# make_bubble_sheet.R
# Generates a one-page, US Letter (8.5 x 11 in) PDF bubble sheet with a name
# line, 30 questions with bubbles A-D, and four corner alignment squares.
# Print or copy as many as you need.
#
# Run in R with:  source("make_bubble_sheet.R")
# Output: bubble_sheet.pdf  and  bubble_layout.csv (bubble positions, in inches
# measured from the top-left corner of the page, for building a scan template).

# ---------------------------------------------------------------- settings
n_questions <- 30
choices     <- c("A", "B", "C", "D")
test_title  <- "Physics Quiz, Chapter 5"
out_pdf     <- "bubble_sheet.pdf"
out_layout  <- "bubble_layout.csv"

# ---------------------------------------------------------------- geometry (inches)
page_w <- 8.5
page_h <- 11
rows_per_col <- 10
n_cols <- ceiling(n_questions / rows_per_col)
if (n_cols > 3) stop("This layout fits at most 30 questions (3 columns of 10).")

r_bubble   <- 0.11               # bubble radius (0.22 in diameter)
col_x0     <- c(0.9, 3.5, 6.1)   # left edge of each question column
num_dx     <- 0.30               # question number sits here (right-aligned)
bub_dx     <- 0.55               # first bubble offset from column edge
bub_step   <- 0.38               # horizontal spacing between bubbles
grid_top   <- 3.50               # y of the first question row (from top)
row_pitch  <- 0.60               # vertical spacing between question rows
header_y   <- 3.10               # y of the A/B/C/D letters

marker_size  <- 0.30             # corner alignment squares
marker_inset <- 0.40
markers_x <- c(marker_inset, page_w - marker_inset - marker_size)
markers_y <- c(marker_inset, page_h - marker_inset - marker_size)   # distance from top

Y <- function(y_from_top) page_h - y_from_top   # convert to R's bottom-up y

# ---------------------------------------------------------------- bubble positions
q <- seq_len(n_questions)
q_col <- (q - 1) %/% rows_per_col + 1
q_row <- (q - 1) %% rows_per_col + 1
ans <- do.call(rbind, lapply(q, function(i) {
  data.frame(
    label  = paste0("q", i),
    choice = choices,
    x_in   = col_x0[q_col[i]] + bub_dx + bub_step * (seq_along(choices) - 1),
    y_in   = grid_top + row_pitch * (q_row[i] - 1)
  )
}))
write.csv(ans, out_layout, row.names = FALSE)

# ---------------------------------------------------------------- draw the sheet
pdf(out_pdf, width = page_w, height = page_h, paper = "special")
par(mai = c(0, 0, 0, 0), xaxs = "i", yaxs = "i")
plot.new()
plot.window(xlim = c(0, page_w), ylim = c(0, page_h))

# corner alignment squares
for (mx in markers_x) for (my in markers_y) {
  rect(mx, Y(my + marker_size), mx + marker_size, Y(my), col = "black", border = NA)
}

# title, name line
text(0.9, Y(1.0), test_title, adj = c(0, 0.5), cex = 1.3, font = 2)
text(0.9, Y(1.55), "Name:", adj = c(0, 0.5), cex = 1.1)
segments(1.6, Y(1.65), 4.4, Y(1.65), lwd = 1.3)

# directions
text(0.9, Y(2.6),
     "Use pencil. Fill in one bubble per question, completely. Erase fully to change an answer.",
     adj = c(0, 0.5), cex = 0.7)

# answer grid
for (cc in seq_len(n_cols)) {
  text(col_x0[cc] + bub_dx + bub_step * (seq_along(choices) - 1), Y(header_y),
       choices, cex = 0.85, font = 2)
}
symbols(ans$x_in, Y(ans$y_in), circles = rep(r_bubble, nrow(ans)), inches = FALSE,
        add = TRUE, fg = "black", bg = "white", lwd = 1.3)
text(col_x0[q_col] + num_dx, Y(grid_top + row_pitch * (q_row - 1)), q,
     adj = c(1, 0.5), cex = 0.95)

invisible(dev.off())

cat("Wrote", out_pdf, "and bubble positions to", out_layout, "\n")
