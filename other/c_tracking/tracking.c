#include <stdio.h>
#include <stdlib.h>
#define NUM_FLOATS_IN_BBOX_ELEMENT 6
#define NUM_FLOATS_IN_TRACK_ELEMENT 12
#define NUM_CLASSES 4
#define NUM_PHASES 4

struct BoundBox
{
    // tree traversal variables
    struct BoundBox *lnode;
    struct BoundBox *rnode;

    // linkedlist traversal variables
    struct BoundBox *previous;
    struct BoundBox *next;

    // bound box variables
    float xmin;
    float ymin;
    float xmax;
    float ymax;

    float c;
    int *classes;
    int label;
    float score;
};

struct Track
{
    struct Track *previous;
    struct Track *next;

    unsigned int id;
    float delta_x;
    float delta_y;
    char miss;

    char label;
    float score;
    char counted;
    int num_frames;

    float xmin_upd;
    float ymin_upd;
    float xmax_upd;
    float ymax_upd;

    int way;

    float sum_scores[NUM_CLASSES];
};

struct Array
{
    unsigned int num;
    float *data;
};

struct BoundBox *bbox = 0;
struct Track *track = 0;
struct Array arr_bbox;
struct Array arr_track;

void delete_bbox(struct BoundBox *p)
{
    // base case
    if (bbox == 0 || p == 0)
    {
        // printf("case 1\n");
        return;
    }

    // Change next only if next exists
    if (p->next != 0)
    {
        p->next->previous = p->previous;
        // printf("case 3\n");
    }

    // If node to be deleted is the head node
    if (bbox == p)
    {
        bbox = p->next;
        // printf("case 2\n");
    }

    // Change prev only if prev exists
    if (p->previous != 0)
    {
        p->previous->next = p->next;
        // printf("case 4\n");
    }

    free(p);
}

void delete_track(struct Track *p)
{
    // base case
    if (track == 0 || p == 0)
    {
        // printf("case 1\n");
        return;
    }

    // Change next only if next exists
    if (p->next != 0)
    {
        p->next->previous = p->previous;
        // printf("case 3\n");
    }

    // If node to be deleted is the head node
    if (track == p)
    {
        track = p->next;
        // printf("case 2\n");
    }

    // Change prev only if prev exists
    if (p->previous != 0)
    {
        p->previous->next = p->next;
        // printf("case 4\n");
    }

    free(p);
}

void add_bbox(struct BoundBox *p)
{
    // New box is added to the top of the list
    p->previous = 0;
    p->next = bbox;
    if (bbox)
        bbox->previous = p;
    bbox = p;
}

void add_track(struct Track *p)
{
    // New track is added to the top of the list
    p->previous = 0;
    p->next = track;
    if (track)
        track->previous = p;
    track = p;
}

int get_num_bbox()
{
    unsigned int count = 0;
    struct BoundBox *p = bbox;

    while (p)
    {
        count += 1;
        p = p->next;
    }
    return count;
}

int get_num_track()
{
    unsigned int count = 0;
    struct Track *p = track;

    while (p)
    {
        count += 1;
        p = p->next;
    }
    return count;
}

void bbox_array_to_linked_list()
{
    int i = 0;
    struct BoundBox *b;
    for (int k = 0; k < arr_bbox.num; k++)
    {
        b = (struct BoundBox *)malloc(sizeof(struct BoundBox));
        b->xmin = arr_bbox.data[i];
        i++;
        b->ymin = arr_bbox.data[i];
        i++;
        b->xmax = arr_bbox.data[i];
        i++;
        b->ymax = arr_bbox.data[i];
        i++;
        b->label = (int)arr_bbox.data[i];
        i++;
        b->score = arr_bbox.data[i];
        i++;
        add_bbox(b);
    }
}

void track_linked_list_to_array()
{
    //* FORMAT: float[12]

    arr_track.num = get_num_track();
    arr_track.data = (float *)malloc(arr_track.num * sizeof(float) * NUM_FLOATS_IN_TRACK_ELEMENT);

    int i = 0;
    struct Track *p = track;
    while (p)
    {
        arr_track.data[i] = (float)(p->id);
        i++;
        arr_track.data[i] = (float)(p->delta_x);
        i++;
        arr_track.data[i] = (float)(p->delta_y);
        i++;
        arr_track.data[i] = (float)(p->miss);
        i++;

        arr_track.data[i] = (float)(p->label);
        i++;
        arr_track.data[i] = (float)(p->score);
        i++;
        arr_track.data[i] = (float)(p->counted);
        i++;
        arr_track.data[i] = (float)(p->num_frames);
        i++;

        arr_track.data[i] = (float)(p->xmin_upd);
        i++;
        arr_track.data[i] = (float)(p->ymin_upd);
        i++;
        arr_track.data[i] = (float)(p->xmax_upd);
        i++;
        arr_track.data[i] = (float)(p->ymax_upd);
        i++;

        p = p->next;
    }
}

void print_bboxes()
{
    struct BoundBox *p;
    p = bbox;

    printf("\nxmin \tymin \txmax \tymax \tlabel \tscore\n");
    while (p)
    {
        printf("%.3f \t%.3f \t%.3f \t%.3f \t%d \t%.3f\n",
               p->xmin,
               p->ymin,
               p->xmax,
               p->ymax,
               p->label,
               p->score);
        p = p->next;
    }
}

void print_tracks()
{
    struct Track *p = track;
    printf("\nPrinting from C code\n");
    printf("\nid \tdel_x \tdel_y \tmiss \tlabel \tscore \tcntd \tn_fram \txmin_u \tymin_u \txmax_u \tymax_u \tsum_scores\n");
    while (p)
    {
        printf("%d \t%.3f \t%.3f \t%d \t%d \t%.3f \t%d \t%d \t%.3f \t%.3f \t%.3f \t%.3f \t%.3f \t%.3f \t%.3f \t%.3f \t%.3f\n",
               p->id,
               p->delta_x,
               p->delta_y,
               p->miss,

               p->label,
               p->score,
               p->counted,
               p->num_frames,

               p->xmin_upd,
               p->ymin_upd,
               p->xmax_upd,
               p->ymax_upd,

               p->sum_scores[0],
               p->sum_scores[1],
               p->sum_scores[2],
               p->sum_scores[3],
               p->sum_scores[4]);
        p = p->next;
    }
}

void test_bboxes_to_tracks_c(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    arr_bbox.num = in_len / NUM_FLOATS_IN_BBOX_ELEMENT;
    arr_bbox.data = in_data;

    bbox = 0;
    track = 0;

    bbox_array_to_linked_list();

    printf("Num bboxes c: %d\n", get_num_bbox());

    struct BoundBox *p = bbox;
    struct Track *t;
    int i = 0;
    while (p)
    {
        t = (struct Track *)malloc(sizeof(struct Track));

        t->id = i;
        t->delta_x = i + 10;
        t->delta_y = i + 20;
        t->miss = i + 30;

        t->label = p->label;
        t->score = p->score;
        t->counted = i + 40;
        t->num_frames = i + 50;

        t->xmin_upd = p->xmin;
        t->xmax_upd = p->xmax;
        t->ymin_upd = p->ymin;
        t->ymax_upd = p->ymax;

        // t->sum_scores = {0};
        add_track(t);

        p = p->next;
        i++;
    }

    printf("Num tracks c: %d\n", get_num_track());

    print_tracks();
    track_linked_list_to_array();

    // Send data out
    for (int i = 0; i < arr_track.num * NUM_FLOATS_IN_TRACK_ELEMENT; i++)
        out_data[i] = arr_track.data[i];
    out_len[0] = arr_track.num * NUM_FLOATS_IN_TRACK_ELEMENT;
}

//*** INTERFACE TEMPLATE
void interface(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    // code
}

float get_interval_overlap(float a1, float a2, float b1, float b2)
{
    if (b1 < a1)
    {
        if (b2 < a1)
            return 0;
        else
            return __min(a2, b2) - a1;
    }
    else
    {
        if (a2 < b1)
            return 0;
        else
            return __min(a2, b2) - b1;
    }
}

float get_iou(struct BoundBox *bbox, struct Track *track)
{
    float intersect_w = get_interval_overlap(bbox->xmin,
                                             bbox->xmax,
                                             track->xmin_upd,
                                             track->xmax_upd);

    float intersect_h = get_interval_overlap(bbox->ymin,
                                             bbox->ymax,
                                             track->ymin_upd,
                                             track->ymax_upd);

    float intersect = intersect_w * intersect_h;

    float w1 = bbox->xmax - bbox->xmin;
    float h1 = bbox->ymax - bbox->ymin;
    float w2 = track->xmax_upd - track->xmin_upd;
    float h2 = track->ymax_upd - track->ymin_upd;

    float union_val = w1 * h1 + w2 * h2 - intersect;

    return intersect / union_val;
}

void test_get_iou(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    struct BoundBox b =
        {
            .xmin = in_data[0],
            .ymin = in_data[1],
            .xmax = in_data[2],
            .ymax = in_data[3],
        };
    struct Track t =
        {
            .xmin_upd = in_data[4],
            .ymin_upd = in_data[5],
            .xmax_upd = in_data[6],
            .ymax_upd = in_data[7],
        };
    out_data[0] = get_iou(&b, &t);
    out_len[0] = 1;
}

void test_static(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    static int sum;
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    sum += (int)in_data[0];

    out_data[0] = (float)sum;
    out_len[0] = 1.0;

    // code
}

unsigned int new_id = 0;

float TRACKING_START_THRESHOLD = 0.5;
float IOU_TRACKING_THRESHOLD = 0.2;
float WAY_IOA_THRESHOLD = 0.7;
int REMOVE_BROKEN_TRACKS_AFTER_FRAMES = 3;

struct Way
{
    float xmin;
    float ymin;
    float xmax;
    float ymax;
};

struct Way way_0 = {.xmin = 0.0, .ymin = 0.0, .xmax = 0.5, .ymax = 0.5};
struct Way way_1 = {.xmin = 0.5, .ymin = 0.0, .xmax = 1.0, .ymax = 0.5};
struct Way way_2 = {.xmin = 0.0, .ymin = 0.5, .xmax = 0.5, .ymax = 1.0};
struct Way way_3 = {.xmin = 0.5, .ymin = 0.5, .xmax = 1.0, .ymax = 1.0};

struct Way *way_config[4] = {&way_0, &way_1, &way_2, &way_3};

float Y_MAX_START_RATIO = 12.0 / 16.0;
float X_MAX_START_RATIO = 14.0 / 16.0;
float Y_MIN_START_RATIO = 0.01; //1 / 8
float Y_MAX_END_RATIO = 31.0 / 32.0;
float X_MAX_END_RATIO = 31.0 / 32.0;

float phase_counts[4] = {0, 0, 0, 0};

struct Lane
{
    int phase;
    float xmin;
    float xmax;
    float weight;
};

struct Lane lane_00 = {.phase = 0, .xmin = 0.34, .xmax = 0.58, .weight = 1};
struct Lane lane_01 = {.phase = 0, .xmin = 0.58, .xmax = 0.788, .weight = 1};
struct Lane lane_02 = {.phase = -1, .xmin = 0.788, .xmax = 1.0000, .weight = 1};

struct Lane lane_10 = {.phase = 3, .xmin = 0.0, .xmax = 0.251, .weight = 1};
struct Lane lane_11 = {.phase = 2, .xmin = 0.251, .xmax = 0.472, .weight = 1};
struct Lane lane_12 = {.phase = -1, .xmin = 0.472, .xmax = 1.0000, .weight = 1};

struct Lane lane_20 = {.phase = 1, .xmin = 0.076, .xmax = 0.354, .weight = 1};
struct Lane lane_21 = {.phase = 1, .xmin = 0.354, .xmax = 0.592, .weight = 1};
struct Lane lane_22 = {.phase = -1, .xmin = 0.592, .xmax = 1.0000, .weight = 1};

struct Lane lane_30 = {.phase = 3, .xmin = 0.239, .xmax = 0.484, .weight = 1};
struct Lane lane_31 = {.phase = 2, .xmin = 0.484, .xmax = 0.743, .weight = 1};
struct Lane lane_32 = {.phase = -1, .xmin = 0.743, .xmax = 1.0000, .weight = 1};

struct Lane *traffic_config[4][3] = {
    {&lane_00, &lane_01, &lane_02},
    {&lane_10, &lane_11, &lane_12},
    {&lane_20, &lane_21, &lane_22},
    {&lane_30, &lane_31, &lane_32}};

float pcu_config[4] = {1.0, 1.0, 1.0, 1.0};

void track_and_count()
{
    struct Track *t;
    struct BoundBox *b;

    // 1. Update all existing tracks
    t = track;
    while (t)
    {
        // 1.1. Delete counted tracks
        if (t->counted)
        {
            struct Track *t_next = t->next;
            delete_track(t);
            t = t_next;
            continue;
        }

        // 1.2. Get the best bbox: highest IOU with current track

        struct BoundBox *bbox_best_p = 0;
        float bbox_best_iou = IOU_TRACKING_THRESHOLD;

        b = bbox;
        while (b)
        {
            // 1.2.1.  Get the way by checking overlap.
            float ioa_best = WAY_IOA_THRESHOLD;
            int way_best = -1;

            for (int way_i = 0; way_i < 4; way_i++)
            {
                float intersect_w = get_interval_overlap(
                    b->xmin,
                    b->xmax,
                    way_config[way_i]->xmin,
                    way_config[way_i]->xmax);
                float intersect_h = get_interval_overlap(
                    b->ymin,
                    b->ymax,
                    way_config[way_i]->ymin,
                    way_config[way_i]->ymax);

                float intersect = intersect_w * intersect_h;

                float w1 = b->xmax - b->xmin;
                float h1 = b->ymax - b->ymin;
                float area = w1 * h1;
                float ioa = intersect / area;

                if (ioa_best < ioa)
                {
                    ioa_best = ioa;
                    way_best = way_i;
                }
            }

            // 1.2.2. If bbox doesnt overlap well with any quarter -> Delete it
            if (way_best == -1)
            {
                struct BoundBox *b_next = b->next;
                delete_bbox(b);
                b = b->next;
                continue;
            }

            // 1.2.3. If vehicle has not entered, remove it
            float ymax_norm = (b->ymax - way_config[way_best]->ymin) * 2;
            if (ymax_norm < Y_MIN_START_RATIO)
            {
                struct BoundBox *b_next = b->next;
                delete_bbox(b);
                b = b->next;
                continue;
            }

            // 1.2.4. Compare bbox with current track and update max IOU
            float iou = get_iou(b, t);

            if (iou > bbox_best_iou)
            {
                bbox_best_iou = iou;
                bbox_best_p = b;
            }

            b = b->next;
        }

        // 1.3. If no matching bbox found, handle the broken track
        if (!bbox_best_p)
        {
            if (t->miss > REMOVE_BROKEN_TRACKS_AFTER_FRAMES)
            {
                struct Track *t_next = t->next;
                delete_track(t);
                t = t->next;
            }
            else
            {
                t->miss += 1;
                // t->xmin_upd += t->delta_x;
                // t->ymin_upd += t->delta_y;
                // t->xmax_upd += t->delta_x;
                // t->ymax_upd += t->delta_y;
            }
            continue;
        }

        // 1.4. Matching bbox found. Update the track

        float bbox_x = (bbox_best_p->xmin + bbox_best_p->xmax) / 2;
        float bbox_y = (bbox_best_p->ymin + bbox_best_p->ymax) / 2;
        float track_x = (t->xmin_upd + t->xmax_upd) / 2 - t->delta_x;
        float track_y = (t->ymin_upd + t->ymax_upd) / 2 - t->delta_y;
        float delta_x = bbox_x - track_x;
        float delta_y = bbox_y - track_y;

        t->xmin_upd = bbox_best_p->xmin + delta_x;
        t->xmax_upd = bbox_best_p->xmax + delta_x;
        t->ymin_upd = bbox_best_p->ymin + delta_y;
        t->ymax_upd = bbox_best_p->ymax + delta_y;

        t->delta_x = delta_x;
        t->delta_y = delta_y;
        t->counted = 0;
        t->num_frames += 1;
        t->miss = 0;
        t->label = bbox_best_p->label;
        t->score = bbox_best_p->score;
        t->sum_scores[bbox_best_p->label] += bbox_best_p->score;

        // 1.5. If vehicle has left, count it.

        float xmin_norm = (bbox_best_p->xmin - way_config[t->way]->xmin) * 2;
        float xmax_norm = (bbox_best_p->xmax - way_config[t->way]->xmin) * 2;
        float ymin_norm = (bbox_best_p->ymin - way_config[t->way]->ymin) * 2;
        float ymax_norm = (bbox_best_p->ymax - way_config[t->way]->ymin) * 2;

        int vehicle_left = (ymax_norm > Y_MAX_END_RATIO) || (xmax_norm > X_MAX_END_RATIO);
        if (vehicle_left)
        {
            // 1.5.1. Mark it as counted, to be deleted in next frame
            t->counted = 1;

            // 1.5.2. Finalize label and score
            float max_sum_score = -1;
            float total_scores = 0;

            for (int label_i = 0; label_i < NUM_CLASSES; label_i += 1)
            {
                float sum_score = t->sum_scores[label_i];
                total_scores += sum_score;
                if (max_sum_score < sum_score)
                {
                    max_sum_score = sum_score;
                    t->label = label_i;
                }
            }
            t->score = t->sum_scores[t->label] / total_scores;

            // 1.5.3. Find the lane through which vehicle left and increment the weighted phase count
            float x_norm = (xmin_norm + xmax_norm) / 2;

            for (int lane_i = 0; lane_i < 3; lane_i++)
            {
                struct Lane *lane_p = traffic_config[t->way][lane_i];
                if (lane_p->xmin < x_norm && x_norm < lane_p->xmax)
                {
                    phase_counts[traffic_config[t->way][lane_i]->phase] += pcu_config[t->label] * lane_p->weight;
                }
            }
            printf("vehicle left. ID: %d, label: %d, score %f, way %d, ", t->id, t->label, t->score, t->way);
        }

        // 1.6. Track updated with best bbox. Delete the best bbox
        delete_bbox(bbox_best_p);

        // 1.7. Next track
        t = t->next;
    }

    // 2. Add new tracks (By iterating through remaining bboxes)
    b = bbox;
    while (b)
    {
        // 2.1. Decide way: the way with highest overlap (intersection over area)
        float ioa_best = WAY_IOA_THRESHOLD;
        int way_best = -1;
        for (int way_i = 0; way_i < 4; way_i++)
        {
            float intersect_w = get_interval_overlap(b->xmin, b->xmax, way_config[way_i]->xmin, way_config[way_i]->xmax);
            float intersect_h = get_interval_overlap(b->ymin, b->ymax, way_config[way_i]->ymin, way_config[way_i]->ymax);

            float intersect = intersect_w * intersect_h;

            float w1 = b->xmax - b->xmin;
            float h1 = b->ymax - b->ymin;
            float area = w1 * h1;
            float ioa = intersect / area;

            if (ioa_best < ioa)
            {
                ioa_best = ioa;
                way_best = way_i;
            }
        }

        // 2.2. If bbox doesnt overlap well with any way, remove it
        if (way_best == -1)
        {
            struct BoundBox *b_next = b->next;
            delete_bbox(b);
            b = b->next;
            continue;
        }

        // 2.3. Start the track If bbox is within starting limits and has enough confidence
        float xmin_norm = (b->xmin - way_config[way_best]->xmin) * 2;
        float xmax_norm = (b->xmax - way_config[way_best]->xmin) * 2;
        float ymin_norm = (b->ymin - way_config[way_best]->ymin) * 2;
        float ymax_norm = (b->ymax - way_config[way_best]->ymin) * 2;

        int to_start = (b->score > TRACKING_START_THRESHOLD) && (ymin_norm > Y_MIN_START_RATIO) && (xmax_norm < X_MAX_START_RATIO) && (ymax_norm < Y_MAX_START_RATIO);

        if (to_start)
        {

            struct Track *new_track_p = (struct Track *)malloc(sizeof(struct Track));

            new_track_p->way = way_best;

            float h = b->ymax - b->ymin;
            float delta_x = 0;
            float delta_y = h / 2; // Give an inital velocity

            new_track_p->xmin_upd = b->xmin;
            new_track_p->xmax_upd = b->xmax;
            new_track_p->ymin_upd = b->ymin + delta_y;
            new_track_p->ymax_upd = b->ymax + delta_y;

            new_track_p->delta_x = delta_x;
            new_track_p->delta_y = delta_y;
            new_track_p->counted = 0;
            new_track_p->num_frames = 0;

            new_track_p->miss = 0;
            new_track_p->id = new_id;
            new_track_p->label = b->label;
            new_track_p->score = b->score;

            new_track_p->sum_scores[b->label] += b->score;
            new_id += 1;

            add_track(new_track_p);
        }
        // 2.4 Delete the bounding box

        struct BoundBox *b_next = b->next;
        delete_bbox(b);
        b = b->next;
    }
    printf("Num boxes remaining %d \n", get_num_bbox());
    printf("Num tracks %d \n", get_num_track());
}

void tracking_interface(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    arr_bbox.num = in_len / NUM_FLOATS_IN_BBOX_ELEMENT;
    arr_bbox.data = in_data;
    bbox_array_to_linked_list();
    printf("Num bboxes c: %d\n", get_num_bbox());

    track_and_count();

    track_linked_list_to_array();

    // Send data out
    for (int i = 0; i < arr_track.num * NUM_FLOATS_IN_TRACK_ELEMENT; i++)
        out_data[i] = arr_track.data[i];
    out_len[0] = arr_track.num * NUM_FLOATS_IN_TRACK_ELEMENT;
}

float PHASE_GREENS_STATIC[NUM_PHASES] = {17, 12, 17, 7};
float TOTAL_GREEN = 53;
float GREEN_DELTA = 20;
float AVG_CYCLES = 1;
float GREEN_MAX = 27;
float GREEN_MIN = 7;
float TOTAL_GREEN_DEVIATION = 10;
float MIN_COUNT = 5;

float current_greens[NUM_PHASES] = {0, 0, 0, 0};
float sum_excess = 0;
float sum_valid = 0;

// void assign_green(float green, int phase_i)
// {
//     green = (float)round(green);
//     if (green > GREEN_MAX)
//     {
//         sum_excess += GREEN_MAX - green;
//         current_greens[phase_i] = GREEN_MAX;
//     }
//     else if (green < GREEN_MIN)
//     {
//         sum_excess -= GREEN_MIN - green;
//         current_greens[phase_i] = GREEN_MIN;
//     }
//     else
//         current_greens[phase_i] = green;
// }

// float abs(float x)
// {
//     if (x > 0)
//         return x;
//     else
//         return -x;
// }

// void calculate_greens()
// {
//     float sum_count = 0;
//     for (int phase_i = 0; phase_i < NUM_PHASES; phase_i++)
//         sum_count += phase_counts[phase_i];

//     for (int phase_i = 0; phase_i < NUM_PHASES; phase_i++)
//     {
//         if (sum_count < MIN_COUNT)
//         {
//             current_greens[phase_i] = PHASE_GREENS_STATIC[phase_i];
//             continue;
//         }

//         float ratio = phase_counts[phase_i] / sum_count;
//         float green = PHASE_GREENS_STATIC[phase_i] + GREEN_DELTA * ratio - (float)GREEN_DELTA / (float)NUM_PHASES;
//         assign_green(green, phase_i);
//     }

//     while (abs(sum_excess) > TOTAL_GREEN_DEVIATION)
//     {
//         sum_valid = TOTAL_GREEN - sum_excess;

//         for (int phase_i = 0; phase_i < NUM_PHASES; phase_i++)
//         {
//             float green = current_greens[phase_i];
//             if (GREEN_MIN < green && green < GREEN_MAX)
//             {
//                 if (sum_valid == 0)
//                     break;
//                 float excess = sum_excess * green / sum_valid;
//                 sum_excess -= excess;
//                 green += excess;
//                 assign_green(green, phase_i);
//             }
//         }
//         for (int phase_i = 0; phase_i < NUM_PHASES; phase_i++)
//         {
//             phase_counts[phase_i] = 0;
//         }
//         sum_excess = 0;
//         sum_valid = 0;
//     }
// }