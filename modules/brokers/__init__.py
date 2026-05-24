from modules.brokers.spokeo import SpokeoModule
from modules.brokers.whitepages import WhitepagesModule
from modules.brokers.beenverified import BeenVerifiedModule
from modules.brokers.intelius import InteliusModule
from modules.brokers.radaris import RadarisModule
from modules.brokers.peoplefinder import PeopleFinderModule
from modules.brokers.instantcheckmate import InstantCheckmateModule
from modules.brokers.truthfinder import TruthFinderModule
from modules.brokers.usphonebook import USPhonebookModule
from modules.brokers.fastpeoplesearch import FastPeopleSearchModule

ALL_BROKERS = [
    SpokeoModule(),
    WhitepagesModule(),
    BeenVerifiedModule(),
    InteliusModule(),
    RadarisModule(),
    PeopleFinderModule(),
    InstantCheckmateModule(),
    TruthFinderModule(),
    USPhonebookModule(),
    FastPeopleSearchModule(),
]
