# Builds every guide's example at once, so the code on the site is code that compiles
project('orbylis-guide-examples', 'vala', 'c')

foreach example : ['layouts', 'actions', 'settings', 'appearance', 'files', 'feedback', 'dock', 'translate', 'indicator', 'agent-tasks']
    subdir(example)
endforeach
