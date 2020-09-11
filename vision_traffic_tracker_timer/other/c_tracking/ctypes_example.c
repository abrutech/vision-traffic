#include <stdio.h>
#include <stdlib.h>
#define NUM_FLOATS_IN_BBOX_ELEMENT 6



//*** INTERFACE TEMPLATE
void interface_template(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    // code
}

//*** Interface example
void interface_example(unsigned int in_len, const void *in_data_v, void *out_num_v, void *out_data_v)
{
    float *in_data = (float *)in_data_v;
    float *out_data = (float *)out_data_v;
    float *out_len = (float *)out_num_v;

    out_data[0] = 0;
    out_data[1] = 1;
    out_data[2] = 0;

    for (int i=0; i<in_len; i++)
    {
        out_data[0] += in_data[i];
        out_data[1] *= in_data[i];
        out_data[2] += 5;
    }
    out_len[0] = 3; // out_len is a pointer, supposed to contain a single integer 
                    // (that denotes the len of out_data). Easiest way to deref it is out_len[0]
}



//*---------- Linked List code I wrote. Unrelated to this example. Might be useful for u.

struct BoundBox *bbox = 0;
struct Array arr_bbox;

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

struct Array
{
    unsigned int num;
    float *data;
};

void delete_bbox(struct BoundBox *p)
{
    if (p == 0)
        return;
    else if (p->previous == 0)
    {
        p->next->previous = 0;
        bbox = p->next;
    }
    else if (p->next == 0)
        p->previous->next = 0;
    else
    {
        p->previous->next = p->next;
        p->next->previous = p->previous;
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

void bbox_linked_list_to_array()
{
    //* FORMAT: float[6]
    //* [xmin, ymin, xmax, ymax, label, score]

    arr_bbox.num = get_num_bbox();
    arr_bbox.data = (float *)malloc(arr_bbox.num * sizeof(float) * NUM_FLOATS_IN_BBOX_ELEMENT);

    int i = 0;
    struct BoundBox *p = bbox;
    while (p)
    {
        arr_bbox.data[i] = p->xmin;
        i++;
        arr_bbox.data[i] = p->ymin;
        i++;
        arr_bbox.data[i] = p->xmax;
        i++;
        arr_bbox.data[i] = p->ymax;
        i++;
        arr_bbox.data[i] = p->label;
        i++;
        arr_bbox.data[i] = p->score;
        i++;

        p = p->next;
    }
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

float get_iou_bbox(struct BoundBox *bbox1, struct BoundBox *bbox2)
{
    float intersect_w = get_interval_overlap(bbox1->xmin,
                                             bbox1->xmax,
                                             bbox2->xmin,
                                             bbox2->xmax);

    float intersect_h = get_interval_overlap(bbox1->ymin,
                                             bbox1->ymax,
                                             bbox2->ymin,
                                             bbox2->ymax);

    float intersect = intersect_w * intersect_h;

    float w1 = bbox1->xmax - bbox1->xmin;
    float h1 = bbox1->ymax - bbox1->ymin;
    float w2 = bbox2->xmax - bbox2->xmin;
    float h2 = bbox2->ymax - bbox2->ymin;

    float union_val = w1 * h1 + w2 * h2 - intersect;

    return intersect / union_val;
}