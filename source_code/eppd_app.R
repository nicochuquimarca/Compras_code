# Ecuador Public Procurement Data (EPPD) dashboard
# Author: Nicolás Chuquimarca

# v.0.1: 2023-10-19 Run app for the first time
# 

# Shinny manual : http://shiny.rstudio.com/


library(shiny)

# Define UI for application that draws a histogram
ui <- fluidPage(

    # Application title
    titlePanel("Ecuador Public Procurement Data"),

    # Sidebar with a slider input for number of bins 
    sidebarLayout(
        sidebarPanel(
            # Check box for the years
            selectInput("years_filter",
                        label = p("Years"),
                        choices = list("No year chosen" = 1,
                                       "2015" = 2015, "2016" = 2016, 
                                       "2017" = 2017, "2018" = 2018,
                                       "2019" = 2019, "2020" = 2020,
                                       "2021" = 2021, "2022" = 2022,
                                       "2023" = 2023),
                        selected = 1,
                        multiple = T),
            
          
            # Slider for the histogram
            sliderInput("bins",
                        "Number of bins:",
                        min = 5,
                        max = 50,
                        value = 30)
        ),

        # Show a plot of the generated distribution
        mainPanel(
           plotOutput("distPlot")
        )
    )
)

# Define server logic required to draw a histogram
server <- function(input, output) {

    output$distPlot <- renderPlot({
        # generate bins based on input$bins from ui.R
        x    <- faithful[, 2]
        bins <- seq(min(x), max(x), length.out = input$bins + 1)

        # draw the histogram with the specified number of bins
        hist(x, breaks = bins, col = 'darkgray', border = 'orange',
             xlab = 'Waiting time to next eruption (in mins)',
             main = 'Histogram of waiting times')
    })
}

# Run the application 
shinyApp(ui = ui, server = server)
