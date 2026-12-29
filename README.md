# trainset
Microcontrollers for model rails

Assorted code for playing with DC trainsets. This won't make a lot of sense until I've rolled out better documentation...

## Folder structure:

* powercontrol controls the 12V DC system for driving trains. We've not got DCC here so rely on controlling power via the rails themselves
* trackside reads the reed switches that detect trains and lights the signals, on one Pico or several. It has a bench test to start with
* controller runs on the Raspberry Pi that coordinates the Picos
* shared is the wired bus that links them

## Design principles

Since I have plenty of Picos and don't want to complicate things, each device will have one job. We can look at making things more complex later...

Communications are plain serial over two wires plus ground (see shared). Although I am using wireless microcontrollers, I don't want this to be relied upon for comms.