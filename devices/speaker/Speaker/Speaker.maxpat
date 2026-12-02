{
	"patcher": {
		"fileversion": 1,
		"appversion": {
			"major": 8,
			"minor": 6,
			"revision": 4,
			"architecture": "x64",
			"modernui": 1
		},
		"classnamespace": "box",
		"rect": [
			60.0,
			60.0,
			1200.0,
			1000.0
		],
		"openrect": [
			0.0,
			0.0,
			564.0,
			169.0
		],
		"bglocked": 0,
		"openinpresentation": 1,
		"default_fontsize": 10.0,
		"default_fontface": 0,
		"default_fontname": "Arial Bold",
		"gridonopen": 1,
		"gridsize": [
			8.0,
			8.0
		],
		"gridsnaponopen": 1,
		"objectsnaponopen": 1,
		"statusbarvisible": 2,
		"toolbarvisible": 1,
		"boxanimatetime": 200,
		"enablehscroll": 1,
		"enablevscroll": 1,
		"devicewidth": 564.0,
		"description": "Speaker",
		"digest": "",
		"tags": "",
		"style": "",
		"subpatcher_template": "",
		"boxes": [
			{
				"box": {
					"id": "obj-30",
					"maxclass": "jsui",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						520.0,
						300.0,
						60.0
					],
					"outlettype": [
						""
					],
					"presentation": 1,
					"presentation_rect": [
						0.0,
						0.0,
						564.0,
						169.0
					],
					"filename": "speaker.panel.js",
					"parameter_enable": 0,
					"border": 0,
					"annotation": "Speaker sings: a physical model of a man's voice (lungs, vocal folds, throat, tongue, jaw and lips). Type the lyrics (separate the song's lines with /), put Speaker on a MIDI track and write the tune in a clip, one note per syllable, then open the clip and press Render: the take is saved in Music / Speaker Takes, to drag onto an audio track, and Play plays it here. Rendering takes longer than the song. Turn a knob, or hold a key, to hear the voice at once on the chosen vowel. Voice: deep to high. Larynx: how low it sits. Breath: the lungs' pressure (louder, brighter). Folds: pressed to breathy. Tongue: hard to soft (heard in the render only). Jaw: how far it opens on open vowels. Vibrato: its depth. Gain: the preview's level (not the take's).",
					"annotation_name": "Speaker",
					"background": 1
				}
			},
			{
				"box": {
					"id": "obj-1",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						300.0,
						120.0,
						22.0
					],
					"outlettype": [
						"signal",
						"signal",
						""
					],
					"text": "speaker~"
				}
			},
			{
				"box": {
					"id": "obj-2",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 0,
					"patching_rect": [
						40.0,
						350.0,
						60.0,
						22.0
					],
					"text": "plugout~"
				}
			},
			{
				"box": {
					"id": "obj-3",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						20.0,
						90.0,
						22.0
					],
					"outlettype": [
						"bang",
						"int",
						"int"
					],
					"text": "live.thisdevice"
				}
			},
			{
				"box": {
					"id": "obj-4",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						50.0,
						60.0,
						22.0
					],
					"outlettype": [
						"bang",
						"bang",
						"bang"
					],
					"text": "t b b b"
				}
			},
			{
				"box": {
					"id": "obj-5",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						160.0,
						80.0,
						110.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "patch 2026-12-03a"
				}
			},
			{
				"box": {
					"id": "obj-6",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 0,
					"patching_rect": [
						160.0,
						110.0,
						90.0,
						22.0
					],
					"text": "print speaker"
				}
			},
			{
				"box": {
					"id": "obj-7",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						300.0,
						250.0,
						120.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "js speaker.press.js"
				}
			},
			{
				"box": {
					"id": "obj-8",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						300.0,
						160.0,
						50.0,
						22.0
					],
					"outlettype": [
						"int",
						"int",
						"int"
					],
					"text": "notein"
				}
			},
			{
				"box": {
					"id": "obj-9",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						300.0,
						190.0,
						60.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "pack 0 0"
				}
			},
			{
				"box": {
					"id": "obj-10",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						300.0,
						220.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend key"
				}
			},
			{
				"box": {
					"id": "obj-11",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						420.0,
						160.0,
						70.0,
						22.0
					],
					"outlettype": [
						"bang"
					],
					"text": "delay 1000"
				}
			},
			{
				"box": {
					"id": "obj-12",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						420.0,
						190.0,
						60.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "armed 1"
				}
			},
			{
				"box": {
					"id": "obj-13",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						500.0,
						220.0,
						40.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "knob"
				}
			},
			{
				"box": {
					"id": "obj-14",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						160.0,
						160.0,
						70.0,
						22.0
					],
					"outlettype": [
						"bang"
					],
					"text": "delay 1500"
				}
			},
			{
				"box": {
					"id": "obj-15",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						160.0,
						190.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "status"
				}
			},
			{
				"box": {
					"id": "obj-16",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						600.0,
						250.0,
						120.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "js speaker.live.js"
				}
			},
			{
				"box": {
					"id": "obj-17",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						600.0,
						160.0,
						30.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "1"
				}
			},
			{
				"box": {
					"id": "obj-18",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						600.0,
						190.0,
						70.0,
						22.0
					],
					"outlettype": [
						"bang"
					],
					"text": "metro 1000"
				}
			},
			{
				"box": {
					"id": "obj-19",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						600.0,
						220.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "count"
				}
			},
			{
				"box": {
					"id": "obj-20",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 5,
					"patching_rect": [
						600.0,
						280.0,
						200.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						"",
						"",
						""
					],
					"text": "route notes sync syncplay taketempo"
				}
			},
			{
				"box": {
					"id": "obj-21",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						260.0,
						80.0,
						22.0
					],
					"outlettype": [
						"signal"
					],
					"text": "plugphasor~"
				}
			},
			{
				"box": {
					"id": "obj-22",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						620.0,
						340.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend sync"
				}
			},
			{
				"box": {
					"id": "obj-23",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						715.0,
						340.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend syncplay"
				}
			},
			{
				"box": {
					"id": "obj-24",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						810.0,
						340.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend taketempo"
				}
			},
			{
				"box": {
					"id": "obj-25",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						600.0,
						310.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend notes"
				}
			},
			{
				"box": {
					"id": "obj-26",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						800.0,
						340.0,
						260.0,
						22.0
					],
					"outlettype": [
						"",
						""
					],
					"text": "node.script speaker.node.js @autostart 1 @watch 0"
				}
			},
			{
				"box": {
					"id": "obj-27",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 5,
					"patching_rect": [
						800.0,
						380.0,
						220.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						"",
						"",
						""
					],
					"text": "route getnotes take ready takeinfo"
				}
			},
			{
				"box": {
					"id": "obj-28",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						800.0,
						410.0,
						60.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "getnotes"
				}
			},
			{
				"box": {
					"id": "obj-29",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						880.0,
						410.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend take"
				}
			},
			{
				"box": {
					"id": "obj-31",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						1040.0,
						410.0,
						100.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend takeinfo"
				}
			},
			{
				"box": {
					"id": "obj-32",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 6,
					"patching_rect": [
						40.0,
						600.0,
						220.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						"",
						"",
						"",
						""
					],
					"text": "route p render stop play stoptake"
				}
			},
			{
				"box": {
					"id": "obj-33",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						640.0,
						120.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						""
					],
					"text": "route vowel takesync"
				}
			},
			{
				"box": {
					"id": "obj-34",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						280.0,
						640.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "render"
				}
			},
			{
				"box": {
					"id": "obj-35",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						340.0,
						640.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "stop"
				}
			},
			{
				"box": {
					"id": "obj-36",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						640.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "play"
				}
			},
			{
				"box": {
					"id": "obj-37",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						460.0,
						640.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "stop"
				}
			},
			{
				"box": {
					"id": "obj-38",
					"maxclass": "textedit",
					"numinlets": 1,
					"numoutlets": 4,
					"patching_rect": [
						40.0,
						760.0,
						220.0,
						50.0
					],
					"outlettype": [
						"",
						"int",
						"",
						""
					],
					"presentation": 1,
					"presentation_rect": [
						15.0,
						29.0,
						214.0,
						46.0
					],
					"keymode": 0,
					"outputmode": 1,
					"wordwrap": 1,
					"lines": 0,
					"border": 0,
					"rounded": 0,
					"bgcolor": [
						0.06274509803921569,
						0.058823529411764705,
						0.06666666666666667,
						1.0
					],
					"textcolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"fontname": "Menlo",
					"fontsize": 8.0,
					"tabmode": 0,
					"varname": "lyrics_edit"
				}
			},
			{
				"box": {
					"id": "obj-39",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						280.0,
						760.0,
						30.0,
						22.0
					],
					"outlettype": [
						"bang"
					],
					"text": "t b"
				}
			},
			{
				"box": {
					"id": "obj-40",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						280.0,
						790.0,
						60.0,
						22.0
					],
					"outlettype": [
						"bang"
					],
					"text": "delay 300"
				}
			},
			{
				"box": {
					"id": "obj-41",
					"maxclass": "newobj",
					"numinlets": 2,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						830.0,
						130.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						""
					],
					"text": "js speaker.lyrics.js"
				}
			},
			{
				"box": {
					"id": "obj-42",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 3,
					"patching_rect": [
						40.0,
						860.0,
						80.0,
						22.0
					],
					"outlettype": [
						"",
						"",
						""
					],
					"text": "pattr lyrics",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Lyrics",
							"parameter_shortname": "Lyrics",
							"parameter_type": 3,
							"parameter_mmin": 0,
							"parameter_mmax": 1,
							"parameter_initial_enable": 0,
							"parameter_unitstyle": 0,
							"parameter_invisible": 1
						}
					}
				}
			},
			{
				"box": {
					"id": "obj-43",
					"maxclass": "message",
					"numinlets": 2,
					"numoutlets": 1,
					"patching_rect": [
						980.0,
						410.0,
						50.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "resend"
				}
			},
			{
				"box": {
					"id": "obj-44",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						40.0,
						960.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						254.0,
						40.0,
						40.0,
						40.0
					],
					"varname": "Voice",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Voice",
							"parameter_shortname": "Voice",
							"parameter_type": 0,
							"parameter_mmin": -0.5,
							"parameter_mmax": 0.5,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-45",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						1015.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend voice"
				}
			},
			{
				"box": {
					"id": "obj-46",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						1040.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set voice"
				}
			},
			{
				"box": {
					"id": "obj-47",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						130.0,
						960.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						440.0,
						39.0,
						24.0,
						24.0
					],
					"varname": "Larynx",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Larynx",
							"parameter_shortname": "Larynx",
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 1.6,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0.8
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-48",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						130.0,
						1015.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend larynx"
				}
			},
			{
				"box": {
					"id": "obj-49",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						130.0,
						1040.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set larynx"
				}
			},
			{
				"box": {
					"id": "obj-50",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						220.0,
						960.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						480.0,
						39.0,
						24.0,
						24.0
					],
					"varname": "Breath",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Breath",
							"parameter_shortname": "Breath",
							"parameter_type": 0,
							"parameter_mmin": 2.0,
							"parameter_mmax": 12.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								5.7
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-51",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						220.0,
						1015.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend breath"
				}
			},
			{
				"box": {
					"id": "obj-52",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						220.0,
						1040.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set breath"
				}
			},
			{
				"box": {
					"id": "obj-53",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						310.0,
						960.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						520.0,
						39.0,
						24.0,
						24.0
					],
					"varname": "Folds",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Folds",
							"parameter_shortname": "Folds",
							"parameter_type": 0,
							"parameter_mmin": -1.0,
							"parameter_mmax": 1.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-54",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						310.0,
						1015.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend folds"
				}
			},
			{
				"box": {
					"id": "obj-55",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						310.0,
						1040.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set folds"
				}
			},
			{
				"box": {
					"id": "obj-56",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						400.0,
						960.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						440.0,
						117.0,
						24.0,
						24.0
					],
					"varname": "Tongue",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Tongue",
							"parameter_shortname": "Tongue",
							"parameter_type": 0,
							"parameter_mmin": -1.0,
							"parameter_mmax": 1.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								-1.0
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-57",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1015.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend tongue"
				}
			},
			{
				"box": {
					"id": "obj-58",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						400.0,
						1040.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set tongue"
				}
			},
			{
				"box": {
					"id": "obj-59",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						490.0,
						960.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						480.0,
						117.0,
						24.0,
						24.0
					],
					"varname": "Jaw",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Jaw",
							"parameter_shortname": "Jaw",
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 1.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-60",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						490.0,
						1015.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend jaw"
				}
			},
			{
				"box": {
					"id": "obj-61",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						490.0,
						1040.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set jaw"
				}
			},
			{
				"box": {
					"id": "obj-62",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						40.0,
						1090.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						520.0,
						117.0,
						24.0,
						24.0
					],
					"varname": "Vibrato",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Vibrato",
							"parameter_shortname": "Vibrato",
							"parameter_type": 0,
							"parameter_mmin": 0.0,
							"parameter_mmax": 50.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								18.0
							],
							"parameter_unitstyle": 1
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-63",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						1145.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend vibrato"
				}
			},
			{
				"box": {
					"id": "obj-64",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						40.0,
						1170.0,
						90.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend set vibrato"
				}
			},
			{
				"box": {
					"id": "obj-65",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						130.0,
						1090.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"varname": "Preview Vowel",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Preview Vowel",
							"parameter_shortname": "Vowel",
							"parameter_type": 2,
							"parameter_mmin": 0,
							"parameter_mmax": 3,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0,
							"parameter_enum": [
								"Ah",
								"Eh",
								"Ee",
								"Oo"
							]
						}
					}
				}
			},
			{
				"box": {
					"id": "obj-66",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						130.0,
						1145.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend vowel"
				}
			},
			{
				"box": {
					"id": "obj-67",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						220.0,
						1090.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"presentation": 1,
					"presentation_rect": [
						388.0,
						121.0,
						24.0,
						24.0
					],
					"varname": "Preview Gain",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Preview Gain",
							"parameter_shortname": "Gain",
							"parameter_type": 0,
							"parameter_mmin": -18.0,
							"parameter_mmax": 18.0,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0.0
							],
							"parameter_unitstyle": 4
						}
					},
					"showname": 0,
					"shownumber": 0,
					"panelcolor": [
						0.12156862745098039,
						0.12156862745098039,
						0.12549019607843137,
						1.0
					],
					"dialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activefgdialcolor": [
						0.29411764705882354,
						0.2980392156862745,
						0.3058823529411765,
						1.0
					],
					"activedialcolor": [
						0.8470588235294118,
						0.788235294117647,
						0.6588235294117647,
						1.0
					],
					"needlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"activeneedlecolor": [
						0.9372549019607843,
						0.9333333333333333,
						0.9372549019607843,
						1.0
					],
					"focusbordercolor": [
						0.0,
						0.0,
						0.0,
						0
					]
				}
			},
			{
				"box": {
					"id": "obj-68",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						220.0,
						1145.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend gain"
				}
			},
			{
				"box": {
					"id": "obj-69",
					"maxclass": "live.dial",
					"numinlets": 1,
					"numoutlets": 2,
					"patching_rect": [
						310.0,
						1090.0,
						44.0,
						48.0
					],
					"outlettype": [
						"",
						"float"
					],
					"varname": "Take Sync",
					"parameter_enable": 1,
					"saved_attribute_attributes": {
						"valueof": {
							"parameter_longname": "Take Sync",
							"parameter_shortname": "Sync",
							"parameter_type": 2,
							"parameter_mmin": 0,
							"parameter_mmax": 1,
							"parameter_initial_enable": 1,
							"parameter_initial": [
								0
							],
							"parameter_unitstyle": 0,
							"parameter_enum": [
								"Off",
								"On"
							]
						}
					}
				}
			},
			{
				"box": {
					"id": "obj-70",
					"maxclass": "newobj",
					"numinlets": 1,
					"numoutlets": 1,
					"patching_rect": [
						310.0,
						1145.0,
						80.0,
						22.0
					],
					"outlettype": [
						""
					],
					"text": "prepend takesync"
				}
			}
		],
		"lines": [
			{
				"patchline": {
					"source": [
						"obj-1",
						0
					],
					"destination": [
						"obj-2",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-1",
						1
					],
					"destination": [
						"obj-2",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-3",
						0
					],
					"destination": [
						"obj-4",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						0
					],
					"destination": [
						"obj-5",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-5",
						0
					],
					"destination": [
						"obj-6",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-7",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-8",
						1
					],
					"destination": [
						"obj-9",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-8",
						0
					],
					"destination": [
						"obj-9",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-9",
						0
					],
					"destination": [
						"obj-10",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-10",
						0
					],
					"destination": [
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						0
					],
					"destination": [
						"obj-11",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-11",
						0
					],
					"destination": [
						"obj-12",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-12",
						0
					],
					"destination": [
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						0
					],
					"destination": [
						"obj-14",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-14",
						0
					],
					"destination": [
						"obj-15",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-15",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-13",
						0
					],
					"destination": [
						"obj-7",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						0
					],
					"destination": [
						"obj-17",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-17",
						0
					],
					"destination": [
						"obj-18",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-18",
						0
					],
					"destination": [
						"obj-19",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-19",
						0
					],
					"destination": [
						"obj-16",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-16",
						0
					],
					"destination": [
						"obj-20",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-21",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						1
					],
					"destination": [
						"obj-22",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-22",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						2
					],
					"destination": [
						"obj-23",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-23",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						3
					],
					"destination": [
						"obj-24",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-24",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						0
					],
					"destination": [
						"obj-25",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-25",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-26",
						0
					],
					"destination": [
						"obj-27",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						0
					],
					"destination": [
						"obj-28",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-28",
						0
					],
					"destination": [
						"obj-16",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						1
					],
					"destination": [
						"obj-29",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-29",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-1",
						2
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-20",
						4
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						4
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						3
					],
					"destination": [
						"obj-31",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-31",
						0
					],
					"destination": [
						"obj-16",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-30",
						0
					],
					"destination": [
						"obj-32",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						0
					],
					"destination": [
						"obj-33",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						1
					],
					"destination": [
						"obj-34",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-34",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						2
					],
					"destination": [
						"obj-35",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-35",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						3
					],
					"destination": [
						"obj-36",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-36",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-32",
						4
					],
					"destination": [
						"obj-37",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-37",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						1
					],
					"destination": [
						"obj-39",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-39",
						0
					],
					"destination": [
						"obj-40",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-40",
						0
					],
					"destination": [
						"obj-38",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-38",
						0
					],
					"destination": [
						"obj-41",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-41",
						0
					],
					"destination": [
						"obj-38",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-41",
						1
					],
					"destination": [
						"obj-42",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-42",
						0
					],
					"destination": [
						"obj-41",
						1
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-41",
						2
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-27",
						2
					],
					"destination": [
						"obj-43",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-43",
						0
					],
					"destination": [
						"obj-41",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-44",
						0
					],
					"destination": [
						"obj-45",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-45",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-45",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-44",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-44",
						0
					],
					"destination": [
						"obj-46",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-46",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-47",
						0
					],
					"destination": [
						"obj-48",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-48",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-47",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-47",
						0
					],
					"destination": [
						"obj-49",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-49",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-50",
						0
					],
					"destination": [
						"obj-51",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-51",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-51",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-50",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-50",
						0
					],
					"destination": [
						"obj-52",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-52",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-54",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-54",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-54",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-53",
						0
					],
					"destination": [
						"obj-55",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-55",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-56",
						0
					],
					"destination": [
						"obj-57",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-57",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-57",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-56",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-56",
						0
					],
					"destination": [
						"obj-58",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-58",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-59",
						0
					],
					"destination": [
						"obj-60",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-60",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-60",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-59",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-59",
						0
					],
					"destination": [
						"obj-61",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-61",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-62",
						0
					],
					"destination": [
						"obj-63",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-63",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-63",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-62",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-62",
						0
					],
					"destination": [
						"obj-64",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-64",
						0
					],
					"destination": [
						"obj-26",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-33",
						0
					],
					"destination": [
						"obj-65",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						0
					],
					"destination": [
						"obj-66",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-66",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-66",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-65",
						0
					],
					"destination": [
						"obj-13",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-67",
						0
					],
					"destination": [
						"obj-68",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-68",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-68",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-33",
						1
					],
					"destination": [
						"obj-69",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-69",
						0
					],
					"destination": [
						"obj-70",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-70",
						0
					],
					"destination": [
						"obj-1",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-70",
						0
					],
					"destination": [
						"obj-30",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-70",
						0
					],
					"destination": [
						"obj-16",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-44",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-47",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-50",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-53",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-56",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-59",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-62",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-65",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-67",
						0
					]
				}
			},
			{
				"patchline": {
					"source": [
						"obj-4",
						2
					],
					"destination": [
						"obj-69",
						0
					]
				}
			}
		],
		"dependency_cache": [
			{
				"name": "speaker.panel.js",
				"bootpath": ".",
				"patcherrelativepath": ".",
				"type": "TEXT",
				"implicit": 1
			},
			{
				"name": "speaker.live.js",
				"bootpath": ".",
				"patcherrelativepath": ".",
				"type": "TEXT",
				"implicit": 1
			},
			{
				"name": "speaker.press.js",
				"bootpath": ".",
				"patcherrelativepath": ".",
				"type": "TEXT",
				"implicit": 1
			},
			{
				"name": "speaker.lyrics.js",
				"bootpath": ".",
				"patcherrelativepath": ".",
				"type": "TEXT",
				"implicit": 1
			},
			{
				"name": "speaker.node.js",
				"bootpath": ".",
				"patcherrelativepath": ".",
				"type": "TEXT",
				"implicit": 1
			},
			{
				"name": "speaker~.mxo",
				"type": "iLaX"
			}
		],
		"latency": 0,
		"is_mpe": 0,
		"minimum_live_version": "",
		"minimum_max_version": "",
		"platform_compatibility": 0,
		"project": {
			"version": 1,
			"creationdate": 3590052493,
			"modificationdate": 3590052493,
			"viewrect": [
				0.0,
				0.0,
				300.0,
				500.0
			],
			"autoorganize": 1,
			"hideprojectwindow": 1,
			"showdependencies": 1,
			"autolocalize": 0,
			"contents": {
				"patchers": {}
			},
			"layout": {},
			"searchpath": {},
			"detailsvisible": 0,
			"amxdtype": 1768515945,
			"readonly": 0,
			"devpathtype": 0,
			"devpath": ".",
			"sortmode": 0,
			"viewmode": 0,
			"includepackages": 0
		},
		"autosave": 0,
		"parameters": {
			"obj-42": [
				"Lyrics",
				"Lyrics",
				0
			],
			"obj-44": [
				"Voice",
				"Voice",
				0
			],
			"obj-47": [
				"Larynx",
				"Larynx",
				0
			],
			"obj-50": [
				"Breath",
				"Breath",
				0
			],
			"obj-53": [
				"Folds",
				"Folds",
				0
			],
			"obj-56": [
				"Tongue",
				"Tongue",
				0
			],
			"obj-59": [
				"Jaw",
				"Jaw",
				0
			],
			"obj-62": [
				"Vibrato",
				"Vibrato",
				0
			],
			"obj-65": [
				"Preview Vowel",
				"Vowel",
				0
			],
			"obj-67": [
				"Preview Gain",
				"Gain",
				0
			],
			"obj-69": [
				"Take Sync",
				"Sync",
				0
			],
			"parameterbanks": {
				"0": {
					"index": 0,
					"name": "",
					"parameters": [
						"-",
						"-",
						"-",
						"-",
						"-",
						"-",
						"-",
						"-"
					]
				}
			},
			"inherited_shortname": 1
		}
	}
}