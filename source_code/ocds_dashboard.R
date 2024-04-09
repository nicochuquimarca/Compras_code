                   # Oil Shocks on private sector companies #
# Public Procurement Processes Dashboard #
# Objective    : Build an app to visualize and interact with the data
# Author       : Nicolás Chuquimarca, USFQ
# Versions
# v.0.1: 2023-10-19 Run app for the first time
# v.0.2: 2024-03-22 Improve app and share with USFQ team

# Shinny manual : http://shiny.rstudio.com/


library(shiny)

# Define UI for application that draws a histogram
ui <- fluidPage(

    # App Title # nolint
    titlePanel(
        tags$div( # nolint: indentation_linter.
            #style = "background-color: #004e70; color: white; padding: 20px;",
            style = "background-color: #004e70; color: white; padding: 2px; display: flex; align-items: center; justify-content: space-between;",
            tags$h2("Ecuador Public Procurement Data"),
            tags$img(src = "BIDBlanco.png", height = 75, width = 169,align="right") # h/w ratio = 2.25
        )
    ),
    
    # Data filters
    fluidRow(
      column(1,
          selectInput("year",  # ui object name
                      "Year:", # Filter title
                      c("All",2015,2016,2017), # Values (temporary)
                      selected = "All", # Default value    
                      multiple=T)),     # Allow multiple selection
      column(4,
          selectInput("buyer_id2",     # ui object name
                      "State Entity",  # Filter title
                       c("All","PETROECUADOR"), # Temporary
                      selected= "All", # Default value 
                      multiple = T))   # Allow multiple selections
    ), # Close fluidRow
    
    # Sidebar with a slider input for number of bins 
    sidebarLayout(
        sidebarPanel(
        # Slider for the histogram
            sliderInput("bins",
                        "Number of bins:",
                        min = 5,
                        max = 50,
                        value = 30)),
        # Show a plot of the generated distribution
        mainPanel(
          # Play with html codes
          h1("First level title"),       # Header
          h2("Second level title"),      # Header
          h3("Third level title"),       # Header
          h4("Fourth level title"),      # Header
          h5("Fifth level title"),       # Header
          h6("Sixth level title"),       # Header
          p("This is a long paragraph"), # Paragraph
          a("https://www.iadb.org/es"),  # Hyper links
          br(),                           # Line break
          p("This is my second paragraph
             but my first time coding R from VsCode"), # Line break
          plotOutput("distPlot")
          ) # main Panel end
    ) # sidebarLayout end
) # fluidPage end, ui end

# Define server logic required to draw a histogram
server <- function(input, output) {
    output$distPlot <- renderPlot({ # nolint
        # generate bins based on input$bins from ui.R
        x    <- faithful[, 2]
        bins <- seq(min(x), max(x), length.out = input$bins + 1)

        # draw the histogram with the specified number of bins # nolint
        hist(x, breaks = bins, col = 'darkgray', border = 'orange',
             xlab = 'Waiting time to next eruption (in mins)', # nolint: indentation_linter.
             main = 'Histogram of waiting times')
    })
}

# Run the application 
shinyApp(ui = ui, server = server)
