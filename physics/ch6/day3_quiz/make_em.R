

for(i in 1:2){
  rmarkdown::render("momentum_quiz.Rmd", params = list(version = i), output_file = paste0("momentum_quiz_v",sprintf("%02d",i),".pdf"))
  rmarkdown::render("momentum_quiz.Rmd", params = list(version = i, key = TRUE), output_file = paste0("momentum_quiz_v",sprintf("%02d",i),"_key.pdf"))
}
