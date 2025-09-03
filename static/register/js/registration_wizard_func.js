jQuery(function($) {
    "use strict";
    
    // Set the form action


    // Initialize the wizard
    $("#wizard_container").wizard({
        stepsWrapper: "#wrapped",
        submit: ".submit",
        beforeSelect: function(event, state) {
            if ($("input#website").val().length !== 0) {
                return false;
            }
            if (!state.isMovingForward) {
                return true;
            }
            var inputs = $(this).wizard("state").step.find(":input");
            return !inputs.length || !!inputs.valid();
        }
    }).validate({
        errorPlacement: function(error, element) {
            if (element.is(":radio") || element.is(":checkbox")) {
                error.insertBefore(element.next());
            } else {
                error.insertAfter(element);
            }
        }
    });

    // Initialize progress bar
    $("#progressbar").progressbar();

    // Update progress bar and step counter
    $("#wizard_container").wizard({
        afterSelect: function(event, state) {
            $("#progressbar").progressbar("value", state.percentComplete);
            $("#location").text("(" + state.stepsComplete + "/" + state.stepsPossible + ")");
        }
    });

    // Form submission event
    $("form").on("submit", function() {
        var form = $("form#wrapped");
        form.validate();
        if (form.valid()) {
            $("#loader_form").fadeIn();
        }
    });
});
