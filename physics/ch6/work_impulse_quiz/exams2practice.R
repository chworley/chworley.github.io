## exams2practice(): turn R/exams exercise files (.Rmd or .Rnw) into a single
## self-contained practice web page (host it anywhere, e.g. GitHub Pages).
## A full guide is in exams2practice_guide.Rmd.
##
## Modes:
##
##   mode = "open" (default): a menu of problem types. Students pick any type
##     and practice it as much as they like, getting a new random version each
##     time. A type earns a check mark at its goal: `goal` correct in a row
##     (streak = TRUE) or `goal` correct in total (streak = FALSE). After a
##     wrong answer they may try the same version once more (retry = TRUE).
##     Class examples: the first `examples` versions of each type (default 3)
##     are the same numbered examples for everyone (Example 1, 2, 3). You
##     present them from the teacher view; students see them on the type's
##     Examples page to take notes, and "Show me an example" during practice
##     shows them worked out. Practice never uses them. The score sheet lists
##     every type, with a code.
##     With locked = TRUE (default), problem types start locked; the teacher
##     view shows a word code to unlock each one, and one that unlocks all.
##     Class examples appear on each type's practice screen ("Class examples:
##     Example 1, 2, 3"), for following along in class; they never count.
##     Mixed practice: mixed = TRUE adds a "Mixed practice" button that serves
##     problems from all unlocked types (no goal); mixed = 5 gives it its own
##     check mark at 5 correct (in a row, if streak = TRUE). mixed_order =
##     "shuffle" (default) deals each unlocked type once, in random order, before
##     any repeats and never the same type twice in a row; "random" picks freely.
##     Mixed practice doesn't count toward the types' own check marks.
##     Quizzes: in the teacher view, "Make a quiz" picks problem types (in
##     order, repeats allowed) and an optional goal score, and gives a student
##     link to that quiz (page.html#quiz/CODE). Students open it, answer every question, submit, and can
##     retake with new versions (best score counts). Practice and examples are
##     locked while a quiz is open, and the page counts how often the quiz page
##     was left. Quiz codes refer to types by position: when rebuilding, add new
##     exercise files at the end so old quiz codes still work.
##
##   mode = "quiz": each file is one question (list a file twice for two
##     versions of it). Students answer everything, submit, see which questions
##     were right (not the answers), and can retake with new versions. Their
##     best score counts. With target = 8 the score sheet appears once they
##     score 8 or better. Solutions are hidden unless show_solution = TRUE.
##
##   mode = "projector": a page with only the teacher view (e.g. warm-ups).
##
## Teacher view: open the page with #teacher at the end of its address. Show
## class examples or random versions, type a student's 6-letter version code to
## pull up their exact problem, reveal answers, show unlock codes, make quizzes,
## and check score sheets. Each version has its own link: page.html#teacher/KMRTQZ.
## Open the student view in another tab to model the steps for the class.
##
## Password: password_file = "~/teacher_password.txt" (a text file whose first
## line is the password; keep it OUTSIDE your website's folder). The page
## stores only a slow hash of it (PBKDF2), but the file is public, so use a
## password you don't use anywhere else. Needs the openssl package. Without a
## password_file, anyone who adds #teacher to the address gets the teacher view.
##
## Students' progress is saved in their browser. A "Save code" button gives a
## code they can paste into the same page on another computer.
##
## Rebuilding: the versions are random but reproducible. The same files, n,
## title, and seed give the same versions, so version codes, links, unlock
## codes, verification codes, and save codes keep working after a rebuild. The
## seed defaults to a number made from the title; pass seed = to get a
## different set of versions.
##
## Supported exercise types: num, schoice, mchoice, string, and cloze made of
## those four (cloze parts can be placed inline with ##ANSWER1##, ##ANSWER2##, ...).
## Line answers: a string answer written as line:A,B,C (meaning A x + B y + C = 0)
## is checked as a line: students may type it in any form, e.g. y - 1 = 2(x - 3),
## y = 2x - 5, or 2x - y = 5, and see a live preview of how it was read.
##
## Requires the packages exams, jsonlite, and base64enc, plus pandoc.
##
## Examples:
##   source("exams2practice.R")
##   exams2practice(c("transversal_angles.Rmd", "foot_of_perpendicular.Rmd"),
##                  n = 40, goal = c(3, 2), title = "Practice: Parallel Lines",
##                  password_file = "~/teacher_password.txt")
##   exams2practice(c("transversal_angles.Rmd", "transversal_angles.Rmd",
##                    "foot_of_perpendicular.Rmd"),
##                  mode = "quiz", target = 2, title = "Test 5 review")

exams2practice <- function(file, n = 30L, title = "Practice",
  mode = c("open", "quiz", "projector", "practice"),
  goal = 3L, streak = TRUE, retry = TRUE, examples = 3L,
  locked = TRUE, mixed = FALSE, mixed_order = c("shuffle", "random"),
  target = NULL, show_solution = NULL, password_file = NULL, seed = NULL,
  name = NULL, dir = ".", template = "practice_template.html", key = NULL, browse = FALSE,
  nsamp = NULL, edir = NULL, tdir = NULL, sdir = NULL, verbose = FALSE, quiet = TRUE,
  resolution = 100, width = 4, height = 4, svg = FALSE)
{
  for (pkg in c("exams", "jsonlite", "base64enc")) {
    if (!requireNamespace(pkg, quietly = TRUE)) stop("please install the '", pkg, "' package")
  }
  if (!file.exists(template)) stop("cannot find the template file '", template, "'")
  password <- NULL
  if (!is.null(password_file)) {
    if (!requireNamespace("openssl", quietly = TRUE)) stop("a teacher password needs the 'openssl' package")
    if (!file.exists(password_file)) stop("cannot find the password file '", password_file, "'")
    password <- trimws(readLines(password_file, n = 1L, warn = FALSE, encoding = "UTF-8"))
    if (length(password) == 0L || !nzchar(password)) stop("the first line of '", password_file, "' is empty")
  }
  mode <- match.arg(mode)
  if (mode == "practice") mode <- "open"
  mixed_order <- match.arg(mixed_order)
  ## mixed practice (open mode): FALSE = none, TRUE = no goal, a number = that many correct for a check mark
  mixed_goal <- if (isTRUE(mixed)) 0L else if (is.numeric(mixed) && length(mixed) == 1L && mixed > 0) as.integer(mixed) else NA_integer_
  ## number of class examples per problem type (open mode); n includes them
  if (is.logical(examples)) examples <- if (isTRUE(examples)) 3L else 0L
  examples <- max(0L, as.integer(examples))
  if (mode != "open") examples <- 0L
  if (examples > 0L && n - examples < 5L)
    stop("n = ", n, " leaves only ", n - examples, " practice versions after ", examples,
      " examples; use a larger n (n counts the examples too)")
  ## by default, quizzes don't show solutions (so a retake still means something)
  if (is.null(show_solution)) show_solution <- (mode != "quiz")
  if (mode == "quiz" && !is.null(target)) {
    nq <- length(file)
    target <- as.integer(target)
    if (target < 1L || target > nq) stop("target must be between 1 and the number of questions (", nq, ")")
  }

  ## reproducible versions: seed from the title unless given; the user's own
  ## random number stream is put back afterwards
  if (is.null(seed)) {
    codes <- utf8ToInt(enc2utf8(title))
    seed <- sum(codes * seq_along(codes)) %% 1000003L
  }
  had_seed <- exists(".Random.seed", envir = globalenv(), inherits = FALSE)
  if (had_seed) old_seed <- get(".Random.seed", envir = globalenv(), inherits = FALSE)
  on.exit({
    if (had_seed) assign(".Random.seed", old_seed, envir = globalenv())
    else if (exists(".Random.seed", envir = globalenv(), inherits = FALSE)) rm(".Random.seed", envir = globalenv())
  }, add = TRUE)
  set.seed(seed)
  if (is.null(name)) name <- gsub("^_+|_+$", "", gsub("[^a-z0-9]+", "_", tolower(title)))
  if (is.null(key)) key <- paste(sample(c(letters, LETTERS, 0:9), 16L, replace = TRUE), collapse = "")
  ## (two draws kept only so the versions match pages built by earlier versions of this script)
  invisible(sample(c(letters, LETTERS, 0:9), 16L, replace = TRUE))
  invisible(sample(c(letters, 0:9), 6L, replace = TRUE))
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
      {
        sol <- trimws(as.character(sol))
        if (length(sol) == 1L && grepl("^line:", sol)) {
          ## a line answer: "line:A,B,C" means A x + B y + C = 0; students may type any equivalent equation
          abc <- as.numeric(strsplit(sub("^line:", "", sol), ",")[[1L]])
          if (length(abc) != 3L || any(is.na(abc)) || all(abc[1:2] == 0))
            stop("a line answer must look like line:A,B,C (for A x + B y + C = 0), not '", sol, "'")
          list(type = "line", label = label, sol = I(abc))
        } else {
          list(type = "string", label = label, sol = I(sol))
        }
      })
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
      name = {
        nm <- rval[[1L]][[j]]$metainfo$name
        if (is.null(nm) || !nzchar(nm)) nm <- sub("\\.[^.]*$", "", basename(rval[[1L]][[j]]$metainfo$file))
        nm
      },
      goal = goal[j],
      variants = lapply(seq_along(rval), function(i) make_variant(rval[[i]][[j]])))
  })

  html_escape <- function(s) {
    s <- gsub("&", "&amp;", s, fixed = TRUE)
    s <- gsub("<", "&lt;", s, fixed = TRUE)
    gsub(">", "&gt;", s, fixed = TRUE)
  }
  template_text <- paste(readLines(template, encoding = "UTF-8", warn = FALSE), collapse = "\n")

  ## PBKDF2-HMAC-SHA256 (one 32-byte block), matching the browser's WebCrypto
  pbkdf2_sha256 <- function(password, salt, iter) {
    hmac <- function(x) { h <- unclass(openssl::sha256(x, key = password)); attributes(h) <- NULL; h }
    u <- hmac(c(salt, as.raw(c(0L, 0L, 0L, 1L))))
    out <- u
    for (i in seq_len(iter - 1L)) { u <- hmac(u); out <- xor(out, u) }
    out
  }
  ## check PBKDF2 against a published test vector before using it
  if (!is.null(password)) {
    hx <- function(s) as.raw(strtoi(substring(s, seq(1, nchar(s), 2), seq(2, nchar(s), 2)), 16L))
    if (!identical(pbkdf2_sha256("password", charToRaw("salt"), 2L),
                   hx("ae4d0c95af6b46d32d0adff928f06dd02a303f8ef3c251dfd6e2d85a95474c43")))
      stop("teacher password self-test failed (PBKDF2); please report this")
  }

  ## write the page: the data is scrambled so answers are not readable in the source
  write_page <- function(payload, key, out) {
    json <- jsonlite::toJSON(payload, auto_unbox = TRUE, digits = NA, null = "null")
    bytes <- charToRaw(enc2utf8(as.character(json)))
    keyb <- rep_len(charToRaw(key), length(bytes))
    encoded <- base64enc::base64encode(as.raw(bitwXor(as.integer(bytes), as.integer(keyb))))
    page <- template_text
    page <- sub("{{TITLE}}", html_escape(payload$title), page, fixed = TRUE)
    page <- sub("{{KEY}}", key, page, fixed = TRUE)
    page <- sub("{{PAYLOAD}}", encoded, page, fixed = TRUE)
    con <- file(out, open = "w", encoding = "UTF-8")
    writeLines(page, con)
    close(con)
    out
  }

  payload <- list(title = title, mode = mode, streak = isTRUE(streak),
    retry = isTRUE(retry), examples_n = examples, locks = isTRUE(locked) && mode == "open",
    show_solution = isTRUE(show_solution), exercises = exercises)
  if (mode == "quiz" && !is.null(target)) payload$target <- target
  if (mode == "open" && !is.na(mixed_goal) && nex >= 2L) payload$mixed <- list(goal = mixed_goal, order = mixed_order)
  if (!is.null(password)) {
    iter <- 100000L
    salt <- openssl::rand_bytes(16L)
    payload$teacher <- list(salt = base64enc::base64encode(salt), iter = iter,
      hash = base64enc::base64encode(pbkdf2_sha256(enc2utf8(password), salt, iter)))
  }
  out <- write_page(payload, key, file.path(dir, paste0(name, ".html")))
  message(sprintf("Wrote %s (%s mode, %d exercise%s x %d versions%s, seed %d)", out, mode, nex,
    if (nex == 1) "" else "s", n,
    if (examples > 0L) sprintf(": %d class examples + %d for practice", examples, n - examples) else "",
    as.integer(seed)))
  message(if (is.null(password))
    "Teacher view: add #teacher to the address (no password set, so anyone can open it)"
  else "Teacher view: add #teacher to the address (password protected)")

  if (browse) utils::browseURL(out)
  invisible(out)
}
