source("exams2practice.R")


exams2practice(c("power_energy_time.Rmd","lifting_power.Rmd","block_and_tackle.Rmd"),locked = F,examples = 3,
               n = 200, goal = c(3,3,3),retry = F,mixed = F,
               title = "Power and Lifting",
               password_file = "C://Users/cworley/OneDrive - The Williston Northampton School/Documents/psswrd/pw.txt")

# exams2practice(c("transversal_angles.Rmd", "polygon_angles.Rmd", "circumcenter.Rmd",
#                  "closest_point.Rmd", "area_subtraction.Rmd"),
#                n = 40, goal = c(5, 3, 2, 2, 2),
#                title = "Parallel Lines and Triangle Centers",
#                password_file = "../../../psswrd/pw.txt")
# exams2practice(c("transversal_angles.Rmd", "transversal_angles.Rmd",
#                  "foot_of_perpendicular.Rmd"),
#                mode = "quiz", target = 2, title = "Test 5 review")


