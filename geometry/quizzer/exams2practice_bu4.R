requireNamespace("openssl")## exams2practice(): turn R/exams exercise files (.Rmd or .Rnw) into a single
## self-contained practice web page.
##
## Students enter their name, get random versions of each exercise, and must
## reach a goal (e.g., 3 correct in a row) for each one. At the end they see a
## score sheet with a verification code to screenshot and submit.
##
## Supported exercise types: num, schoice, mchoice, string, and cloze made of
## those four (cloze parts can be placed inline with ##ANSWER1##, ##ANSWER2##, ...).
##
## Requires the packages exams, jsonlite, and base64enc (all usually installed
## alongside exams/rmarkdown), plus pandoc.
##
## Example:
##   source("exams2practice.R")
##   exams2practice("transversal_angles.Rmd", n = 40, goal = 3,
##                  title = "Parallel Lines and Transversals")
##
## Several exercises in one set (each with its own goal):
##   exams2practice(c("transversal_angles.Rmd", "foot_of_perpendicular.Rmd"),
##                  goal = c(3, 2), title = "Practice: Days 1-2")
##
## Quiz mode: each file is one question (list a file twice for two versions of
## it). Students answer every question, submit, see which ones were right (but
## not the answers), and can retake with new versions. Their best score counts.
## With target = 8, the score sheet appears only once they score 8 or better;
## without a target, it appears after any submitted try.
##   exams2practice(c("transversal_angles.Rmd", "transversal_angles.Rmd",
##                    "foot_of_perpendicular.Rmd"),
##                  mode = "quiz", target = 2, title = "Test 5 review")
## Solutions are hidden in quizzes unless show_solution = TRUE.
##
## Teachers can check a screenshot's code by opening the page with #verify
## at the end of its address.

exams2practice <- function(file, n = 30L, title = "Practice", goal = 3L,
  streak = TRUE, show_solution = NULL, mode = c("practice", "quiz"), target = NULL,
  name = NULL, dir = ".",
  template = "practice_template.html", key = NULL, browse = FALSE,
  nsamp = NULL, edir = NULL, tdir = NULL, sdir = NULL, verbose = FALSE, quiet = TRUE,
  resolution = 100, width = 4, height = 4, svg = FALSE)
{
  for (pkg in c("exams", "jsonlite", "base64enc")) {
    if (!requireNamespace(pkg, quietly = TRUE)) stop("please install the '", pkg, "' package")
  }
  if (!file.exists(template)) stop("cannot find the template file '", template, "'")
  mode <- match.arg(mode)
  ## by default, quizzes don't show solutions (so a retake still means something)
  if (is.null(show_solution)) show_solution <- (mode == "practice")
  if (mode == "quiz" && !is.null(target)) {
    nq <- length(file)
    target <- as.integer(target)
    if (target < 1L || target > nq) stop("target must be between 1 and the number of questions (", nq, ")")
  }
  if (is.null(name)) name <- gsub("^_+|_+$", "", gsub("[^a-z0-9]+", "_", tolower(title)))
  if (is.null(key)) key <- paste(sample(c(letters, LETTERS, 0:9), 16L, replace = TRUE), collapse = "")
  if (!dir.exists(dir)) dir.create(dir, recursive = TRUE)

  ## generate n random versions of every exercise, converted to HTML,
  ## with graphics embedded in the page (base64)
  trafo <- exams::make_exercise_transform_html(converter = "pandoc-mathjax", base64 = TRUE)
  rval <- exams::xexams(file, n = n, nsamp = nsamp, dir = tempdir(),
    edir = edir, tdir = tdir, sdir = sdir, verbose = verbose,
    driver = list(
      sweave = list(quiet = quiet, pdf = FALSE, png = !svg, svg = svg,
        resolution = resolution, width = width, height = height, encoding = "UTF-8"),
      read = NULL, transform = trafo, write = NULL))

  nex <- length(rval[[1L]])
  goal <- rep_len(as.integer(goal), nex)

  collapse <- function(x) if (is.null(x)) "" else paste(x, collapse = "\n")

  ## one answer part in the format the page expects
  make_part <- function(type, sol, tol = 0, label = "", choices = NULL) {
    switch(type,
      "num" = list(type = "num", label = label, sol = as.numeric(sol)[1L], tol = as.numeric(tol)[1L]),
      "schoice" = list(type = "schoice", label = label,
        choices = I(as.character(choices)), sol = I(as.logical(sol))),
      "mchoice" = list(type = "mchoice", label = label,
        choices = I(as.character(choices)), sol = I(as.logical(sol))),
      list(type = "string", label = label, sol = I(as.character(sol))))
  }

  ## knitr's automatic "plot of chunk ..." captions (appear e.g. with fig.align)
  strip_captions <- function(s) {
    s <- gsub("<p class=\"caption\">\\s*plot of chunk[^<]*</p>", "", s, perl = TRUE)
    gsub("<figcaption[^>]*>\\s*(<p>)?\\s*plot of chunk[^<]*(</p>)?\\s*</figcaption>", "", s, perl = TRUE)
  }

  make_variant <- function(x) {
    x$question <- strip_captions(x$question)
    x$solution <- strip_captions(x$solution)
    m <- x$metainfo
    tol <- if (is.null(m$tol)) 0 else m$tol
    ql <- x$questionlist
    question <- collapse(x$question)

    parts <- switch(m$type,
      "num"     = list(make_part("num", m$solution, tol)),
      "string"  = list(make_part("string", m$solution)),
      "schoice" = list(make_part("schoice", m$solution, choices = ql)),
      "mchoice" = list(make_part("mchoice", m$solution, choices = ql)),
      "cloze"   = {
        sol <- m$solution
        ct <- m$clozetype
        tol <- rep_len(tol, length(sol))
        g <- rep(seq_along(sol), sapply(sol, length))
        qs <- if (is.null(ql)) vector("list", length(sol)) else split(ql, g)
        lapply(seq_along(sol), function(k) {
          slot <- paste0("##ANSWER", k, "##")
          inline <- grepl(slot, question, fixed = TRUE)
          if (inline) {
            question <<- gsub(slot, sprintf("<span class=\"ans-slot\" data-k=\"%d\"></span>", k),
              question, fixed = TRUE)
          }
          if (ct[k] %in% c("schoice", "mchoice")) {
            make_part(ct[k], sol[[k]], choices = qs[[k]])
          } else {
            make_part(ct[k], sol[[k]], tol = tol[k], label = if (inline) "" else collapse(qs[[k]]))
          }
        })
      },
      stop("exercise type '", m$type, "' is not supported (", m$file, ")"))

    solution <- collapse(c(x$solution,
      if (!is.null(x$solutionlist)) c("<ul>", paste0("<li>", x$solutionlist, "</li>"), "</ul>")))

    list(question = question, solution = solution, parts = parts)
  }

  exercises <- lapply(seq_len(nex), function(j) {
    list(
      name = rval[[1L]][[j]]$metainfo$name,
      goal = goal[j],
      variants = lapply(seq_along(rval), function(i) make_variant(rval[[i]][[j]])))
  })

  payload <- list(title = title, mode = mode, streak = isTRUE(streak),
    show_solution = isTRUE(show_solution), exercises = exercises)
  if (mode == "quiz" && !is.null(target)) payload$target <- target
  json <- jsonlite::toJSON(payload, auto_unbox = TRUE, digits = NA, null = "null")

  ## scramble the answers so they are not readable in the page source
  bytes <- charToRaw(enc2utf8(as.character(json)))
  keyb <- rep_len(charToRaw(key), length(bytes))
  encoded <- base64enc::base64encode(as.raw(bitwXor(as.integer(bytes), as.integer(keyb))))

  html_escape <- function(s) {
    s <- gsub("&", "&amp;", s, fixed = TRUE)
    s <- gsub("<", "&lt;", s, fixed = TRUE)
    gsub(">", "&gt;", s, fixed = TRUE)
  }
  page <- paste(readLines(template, encoding = "UTF-8", warn = FALSE), collapse = "\n")
  page <- sub("{{TITLE}}", html_escape(title), page, fixed = TRUE)
  page <- sub("{{KEY}}", key, page, fixed = TRUE)
  page <- sub("{{PAYLOAD}}", encoded, page, fixed = TRUE)

  out <- file.path(dir, paste0(name, ".html"))
  con <- file(out, open = "w", encoding = "UTF-8")
  writeLines(page, con)
  close(con)

  message(sprintf("Wrote %s (%d exercise%s x %d versions)", out, nex, if (nex == 1) "" else "s", n))
  if (browse) utils::browseURL(out)
  invisible(out)
}
