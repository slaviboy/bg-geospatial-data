# Privacy policy of the app BG Land Surveyor

[На български](#политика-за-поверителност-на-приложението-бг-геодезист)

BG Land Surveyor is a free Android app that shows the parcels of land in Bulgaria, leads you to their boundaries and
helps you measure there. This page says what the app does with your data.

**In short:** there is no account, no advertising and no statistics about you. What you draw, measure, write and
photograph stays on your phone. We, who make the app, receive none of it.

## What the app uses, and why

| What | Why | Where it goes |
|---|---|---|
| Your precise location | to show you on the map, to lead you to a point or along a boundary, to measure points, and to record a walk if you start that | it stays on your phone; the one exception is a correction service that you set up yourself, see below |
| Photos that you take or choose | to keep them with your project or with a corner of a boundary | they stay on your phone, in the app's own folder |
| What you draw, measure and write, your list of parcels, and the last twenty that you opened | to show them to you again | they stay on your phone |
| A satellite receiver of your own, over Bluetooth, a USB cable or your local network | to get its position | the app speaks only with the receiver that you choose |

The app uses your location only if you have allowed it, and only while you are using the app. If you have started to
record a walk, that goes on with the screen off. A notification is there all the time, and you can end it from there.

What you search for is looked up on your phone. It is not kept and not sent.

## What leaves your phone

1. **Downloading maps and data.** The app downloads maps, heights and parcels from
   [this repository](https://github.com/slaviboy/bg-geospatial-data) on GitHub, a service of GitHub, Inc. in the USA. Like every
   website, GitHub sees your IP address, the name and version of the app, and which files are downloaded. A file is of
   an area that is about 2 to 60 km wide, so the files show roughly which part of the country you are looking at. The
   app does not tell GitHub your location. What GitHub does with all this is in
   [its privacy statement](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
2. **A question once a day.** While data from here is on your phone, the app asks GitHub once a day whether any of it
   has been withdrawn, and deletes what has. It does this also while it is closed.
3. **A correction service, if you set one up.** Surveyors can enter the address of a correction service for their own
   satellite receiver. That service gets the name and the password that you entered for it and, if it asks for that,
   the position of your receiver. If its connection is not encrypted, the app asks you before it sends the name and the
   password. What the service does with all this is up to whoever runs it.
4. **What you hand on yourself.** Files, photos and reports go only to the app that you choose when you share them.
   Links are opened in your browser.
5. **Android's backup.** If you have switched on the backup of your phone, Android saves your projects, your lists and
   the settings of the app in your Google account. Photos, downloaded data and passwords are not in it.
6. **Spoken directions.** They are read out by the speech engine of your phone. The app takes a voice that needs no
   network where the phone has one.

Everything the app downloads is encrypted on its way (HTTPS).

GitHub shows us how often each file was downloaded, as it shows everybody. It does not show us by whom.

## How long it is kept, and how you delete it

Everything stays on your phone until you delete it. In the app you can delete projects (they stay in the bin for 30
days unless you empty it), take parcels off your list, forget what you opened, and remove downloaded data. When you
uninstall the app, all that it had on the phone is deleted. Files that you saved elsewhere stay there. A backup is
deleted in the settings of your Google account.

## What the app asks Android for

| Permission | Why |
|---|---|
| `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION` | your location, for what the first table says |
| `FOREGROUND_SERVICE_LOCATION` | to go on recording a walk that you started while the screen is off |
| `INTERNET`, `ACCESS_NETWORK_STATE` | to download data, and only over the networks that you allow |
| `FOREGROUND_SERVICE_DATA_SYNC`, `RECEIVE_BOOT_COMPLETED` | to go on with a download that you asked for when you leave the app, or after the phone was restarted |
| `FOREGROUND_SERVICE`, `WAKE_LOCK` | for both, the walk and the download |
| `POST_NOTIFICATIONS` | to show a download or a recording that is under way |
| `BLUETOOTH_CONNECT` (up to Android 11 `BLUETOOTH`), `ACCESS_LOCAL_NETWORK` | to connect to your own satellite receiver |
| `VIBRATE` | to let you feel how near a point is |
| `ACCESS_WIFI_STATE` | the library that draws the map asks for it; the app itself does not use it |

You can refuse the location, the notifications, Bluetooth and the local network. The rest of the app works without them.

## People in the data about parcels

The data about parcels, buildings and apartments comes from the public files of the Geodesy, Cartography and Cadastre
Agency. It does not say who owns anything, and free text that could name a person is left out. If you find somebody's
name in it all the same, please tell us, and we will remove it.

## Children

The app is not made for children, and it collects no data about anybody.

## Changes and questions

[The history of this page](https://github.com/slaviboy/bg-geospatial-data/commits/main/PRIVACY.md) shows every version of it with
its date. Write your questions and requests on
[the issues page](https://github.com/slaviboy/bg-geospatial-data/issues). Everybody can read what is written there, so leave out
what you want to keep to yourself.

# Политика за поверителност на приложението „БГ Геодезист“

„БГ Геодезист“ е безплатно приложение за Android, което показва поземлените имоти в България, води ви до границите им
и ви помага да измервате на място. Тази страница описва какво прави приложението с вашите данни.

**Накратко:** няма регистрация, няма реклами и няма статистика за вас. Каквото чертаете, измервате, записвате и
снимате, остава на телефона ви. Ние, които правим приложението, не получаваме нищо от това.

## Какво използва приложението и защо

| Какво | Защо | Къде отива |
|---|---|---|
| Точното ви местоположение | за да ви показва на картата, да ви води до точка или по граница, да измерва точки и да записва изминат път, ако го включите | остава на телефона ви; единственото изключение е услуга за корекции, която сами сте настроили – вижте по-долу |
| Снимки, които правите или избирате | за да се пазят към проекта ви или към точка от граница | остават на телефона ви, в папката на приложението |
| Каквото чертаете, измервате и записвате, списъкът ви с имоти и последните двадесет, които сте отваряли | за да ги виждате отново | остават на телефона ви |
| Ваш собствен сателитен приемник – през Bluetooth, USB кабел или локалната ви мрежа | за да се получи позицията му | приложението се свързва само с приемника, който сте избрали |

Приложението използва местоположението ви само ако сте разрешили това и само докато си служите с него. Ако сте включили
записване на път, то продължава и при изгасен екран. През цялото време има известие, от което можете да го спрете.

Каквото търсите, се търси на телефона ви. То не се запазва и не се изпраща.

## Какво напуска телефона ви

1. **Изтегляне на карти и данни.** Приложението изтегля карти, височини и имоти от
   [това хранилище](https://github.com/slaviboy/bg-geospatial-data) в GitHub – услуга на GitHub, Inc. в САЩ. Като всеки сайт,
   GitHub вижда IP адреса ви, името и версията на приложението и кои файлове се изтеглят. Един файл обхваща район,
   широк приблизително от 2 до 60 km, така че по файловете личи коя част от страната разглеждате. Приложението не
   съобщава на GitHub местоположението ви. Какво прави GitHub с тези сведения, пише в
   [неговата декларация за поверителност](https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement).
2. **Един въпрос на ден.** Докато на телефона ви има данни оттук, приложението пита GitHub веднъж на ден дали нещо от
   тях е оттеглено, и изтрива оттегленото. Прави го и когато е затворено.
3. **Услуга за корекции, ако сте настроили такава.** Геодезистите могат да въведат адреса на услуга за корекции за
   собствения си сателитен приемник. Тя получава името и паролата, които сте въвели за нея, и позицията на приемника
   ви, ако поиска. Ако връзката с нея не е криптирана, приложението ви пита, преди да изпрати името и паролата. Какво
   прави услугата с тях, зависи от този, който я поддържа.
4. **Каквото предадете сами.** Файлове, снимки и отчети отиват само в приложението, което изберете при споделяне.
   Връзките се отварят в браузъра ви.
5. **Резервното копие на Android.** Ако сте включили резервното копие на телефона си, Android пази проектите,
   списъците и настройките на приложението в профила ви в Google. Снимките, изтеглените данни и паролите не са в него.
6. **Гласови указания.** Изговаря ги гласовата система на телефона ви. Приложението избира глас, който не се нуждае от
   мрежа, ако телефонът има такъв.

Всичко, което приложението изтегля, пътува криптирано (HTTPS).

GitHub показва на нас, както и на всички, колко пъти е изтеглен всеки файл. Не ни показва от кого.

## Колко време се пази и как се изтрива

Всичко остава на телефона ви, докато не го изтриете. В приложението можете да изтривате проекти (остават в кошчето 30
дни, освен ако не го изпразните), да махате имоти от списъка си, да изчистите отваряните и да премахвате изтеглени
данни. Когато деинсталирате приложението, се изтрива всичко негово на телефона. Файловете, които сте записали другаде,
остават там. Резервното копие се изтрива от настройките на профила ви в Google.

## За какво иска разрешение приложението

| Разрешение | Защо |
|---|---|
| `ACCESS_FINE_LOCATION`, `ACCESS_COARSE_LOCATION` | местоположението ви – за написаното в първата таблица |
| `FOREGROUND_SERVICE_LOCATION` | за да продължи при изгасен екран записването на път, което сте включили |
| `INTERNET`, `ACCESS_NETWORK_STATE` | за да изтегля данни, и то само през мрежите, които сте позволили |
| `FOREGROUND_SERVICE_DATA_SYNC`, `RECEIVE_BOOT_COMPLETED` | за да продължи изтегляне, което сте поискали, когато излезете от приложението или рестартирате телефона |
| `FOREGROUND_SERVICE`, `WAKE_LOCK` | и за двете – за записването и за изтеглянето |
| `POST_NOTIFICATIONS` | за да показва изтегляне или записване, което е в ход |
| `BLUETOOTH_CONNECT` (до Android 11 `BLUETOOTH`), `ACCESS_LOCAL_NETWORK` | за да се свърже със собствения ви сателитен приемник |
| `VIBRATE` | за да усещате колко близо е дадена точка |
| `ACCESS_WIFI_STATE` | иска го библиотеката, която рисува картата; самото приложение не го използва |

Можете да откажете местоположението, известията, Bluetooth и локалната мрежа. Останалата част от приложението работи и
без тях.

## Хората в данните за имотите

Данните за имоти, сгради и самостоятелни обекти идват от публичните файлове на Агенцията по геодезия, картография и
кадастър. В тях не пише кой какво притежава, а свободните текстове, които биха могли да съдържат имена на хора, са
премахнати. Ако въпреки това намерите нечие име, моля пишете ни и ще го премахнем.

## Деца

Приложението не е предназначено за деца и не събира данни за никого.

## Промени и въпроси

[Историята на тази страница](https://github.com/slaviboy/bg-geospatial-data/commits/main/PRIVACY.md) показва всяка нейна версия с
датата ѝ. Пишете въпросите и исканията си на
[страницата за съобщения](https://github.com/slaviboy/bg-geospatial-data/issues). Написаното там се вижда от всички, затова не
включвайте нищо, което искате да запазите за себе си.
