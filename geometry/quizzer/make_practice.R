source("exams2practice.R")


exams2practice(c("transversal_angles.Rmd"),locked = F,examples = 0,
               n = 120, goal = c(8),
               title = "Transversals",
               password_file = "../../../psswrd/pw.txt")

# exams2practice(c("transversal_angles.Rmd", "polygon_angles.Rmd", "circumcenter.Rmd",
#                  "closest_point.Rmd", "area_subtraction.Rmd"),
#                n = 40, goal = c(5, 3, 2, 2, 2),
#                title = "Parallel Lines and Triangle Centers",
#                password_file = "../../../psswrd/pw.txt")
# exams2practice(c("transversal_angles.Rmd", "transversal_angles.Rmd",
#                  "foot_of_perpendicular.Rmd"),
#                mode = "quiz", target = 2, title = "Test 5 review")