#pragma bank 3

#include "hotspots.h"
#include "content.h"
#include "render.h"
#include "campaign_runtime.h"
#include "game_help.h"
#include "world.h"

typedef struct {
    uint8_t x, y, detail_x, detail_y;
    const char *verb;
} Hotspot;

static const Hotspot hotspots[VIEW_COUNT] = {
    [VIEW_BURGUNDY_FRONT] = {72, 34, 96, 58, "Strap / Zipper"},
    [VIEW_BURGUNDY_STRAP] = {67, 43, 96, 57, "Strap / Zipper"},
    [VIEW_HOLDALL_FRONT] = {102, 60, 0, 0, "Label"},
    [VIEW_HOLDALL_LABEL] = {85, 43, 0, 0, "Label"},
    [VIEW_ROSE_FRONT] = {81, 35, 0, 0, "Lapel"},
    [VIEW_ROSE_LINING] = {85, 51, 0, 0, "Lining"},
    [VIEW_JACKET_FRONT] = {105, 63, 0, 0, "Cuff"},
    [VIEW_JACKET_BACK] = {81, 49, 0, 0, "Seam"},
    [VIEW_JACKET_LINING] = {98, 50, 104, 64, "Flap / Fold"},
    [VIEW_JACKET_POCKET] = {88, 49, 99, 62, "Pocket / Fold"},
    [VIEW_PHOTO_FRONT] = {105, 42, 0, 0, "Photograph"},
    [VIEW_PHOTO_BACK] = {83, 56, 73, 42, "Turn / Note"},
    [VIEW_LIGHTER_FRONT] = {101, 59, 0, 0, "Base"},
    [VIEW_LIGHTER_BASE] = {92, 53, 0, 0, "Lid"},
    [VIEW_LIGHTER_OPEN] = {83, 45, 67, 39, "Wheel / Lid"},
    [VIEW_FLOWERS_WRAPPED] = {85, 57, 0, 0, "Wrapping"},
    [VIEW_FLOWERS_OPEN] = {77, 58, 0, 0, "Transit paper"},
    [VIEW_ORNAMENT_FRONT] = {106, 60, 0, 0, "Base"},
    [VIEW_ORNAMENT_BASE] = {94, 49, 0, 0, "Chip"},
    [VIEW_ORNAMENT_LIGHT] = {91, 57, 0, 0, "Reflection"},
    [VIEW_UMBRELLA] = {108, 49, 0, 0, "Taped tip"},
    [VIEW_NET_TOTE] = {81, 38, 0, 0, "Strap knot"},
    [VIEW_KNIT_SCARF] = {89, 62, 0, 0, "Tassel"},
    [VIEW_BIKE_HELMET] = {108, 54, 0, 0, "Sticker"},
    [VIEW_TOOL_CASE] = {56, 55, 0, 0, "Taped latch"}
};

uint8_t has_detail(uint8_t view) BANKED {
    return hotspots[view].detail_x != 0;
}

void draw_hotspot(uint8_t view, uint8_t detail, uint8_t labels) BANKED {
    const Hotspot *spot = &hotspots[view];
    if (labels) label(1, 15, spot->verb);
    focus_marker(detail ? spot->detail_x : spot->x, detail ? spot->detail_y : spot->y);
}

typedef struct {
    uint8_t x, y;
    const char *label;
} CampaignHotspot;

static const CampaignHotspot campaign_details[] = {
    {89, 58, "Two keys"}, {57, 30, "Scratched seven"},
    {110, 43, "Torn edge"}, {79, 43, "Pencil note"},
    {100, 56, "Amber chip"}, {90, 29, "Rubber back"},
    {84, 73, "Missing button"}, {73, 75, "Lining seam"},
    {106, 57, "Dent"}, {64, 48, "Rubbed base"},
    {37, 56, "Thumb repair"}, {95, 58, "Shined palm"},
    {69, 40, "Cover"}, {105, 46, "Return slip"},
    {62, 45, "Enamel nick"}, {51, 45, "Wire loop"},
    {47, 36, "Worn stamp"}, {123, 59, "Replaced eyecup"},
    {91, 27, "Film counter"}, {127, 61, "Knot"},
    {105, 67, "Green edge"}, {122, 62, "Lever"},
    {96, 59, "Route mark"}, {83, 53, "Old baths stop"},
    {81, 48, "Smooth grip"}, {86, 45, "Crescent jaw"},
    {99, 55, "Dent"}, {79, 52, "Tea stain"},
    {60, 48, "Tape label"}, {84, 57, "Pencil marks"},
    {89, 51, "Loose lid"}, {84, 59, "Mixed buttons"},
    {88, 42, "Dimpled tip"}, {80, 61, "Bright rim"},
    {70, 32, "Label"}, {73, 54, "Blue tick"}, {88, 31, "Chipped lip"},
    {97, 67, "Heel nails"}, {86, 32, "Loop"}, {99, 68, "Darn"},
    {87, 35, "Red bass notes"}, {91, 38, "Pencilled rest"},
    {87, 42, "Red slider"}, {77, 51, "Hem notch"},
    {87, 58, "Last ticket"}, {79, 52, "Transfer mark"},
    {77, 39, "White label"}, {89, 56, "Runout scratch"}
};

void draw_campaign_hotspot(uint8_t view) BANKED {
    const CampaignHotspot *point = &campaign_details[view];
    label(1, 15, point->label);
    focus_marker(point->x, point->y);
}

void draw_belonging_view(uint8_t id, uint8_t view, uint8_t pocket) BANKED {
    if (id >= ITEM_HEART_KEYS) {
        campaign_prepare_view(view);
        accent_label(1, 0, campaign_view.name);
        paragraph(12, 3, campaign_view.text);
        if (world.hotspots) draw_campaign_hotspot(view - VIEW_COUNT);
        if (item_info[id].view_count > 1) {
            focus_command(16, campaign_view.action);
            label(1, 17, "B BACK    < > VIEW");
            return;
        }
    } else {
        label(1, 0, item_info[id].name);
        if (item_info[id].view_count) {
            paragraph(12, 3, inspection_views[view].text);
            if (world.hotspots) draw_hotspot(view, 0, 1);
        } else draw_plain_item(id);
    }
    if (pocket) focus_command(16, "Look at pocket");
    label(1, 17, "B BACK");
}
