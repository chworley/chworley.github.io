# rmarkdown::render("momentum_energy_practice_test.Rmd", params = list(version = 2), output_file = "momentum_energy_test_v2.pdf")
# rmarkdown::render("momentum_energy_practice_test.Rmd", params = list(version = 2, key = TRUE), output_file = "momentum_energy_test_v2_key.pdf")
# rmarkdown::render("momentum_energy_practice_test.Rmd", params = list(version = 3), output_file = "momentum_energy_test_v3.pdf")
# rmarkdown::render("momentum_energy_practice_test.Rmd", params = list(version = 3, key = TRUE), output_file = "momentum_energy_test_v3_key.pdf")

rmarkdown::render("momentum_energy_test_new_456.Rmd", params = list(version = 4,include_mc=FALSE), output_file = "momentum_energy_test_v4.pdf")
rmarkdown::render("momentum_energy_test_new_456.Rmd", params = list(version = 4, key = TRUE,include_mc=FALSE), output_file = "momentum_energy_test_v4_key.pdf")