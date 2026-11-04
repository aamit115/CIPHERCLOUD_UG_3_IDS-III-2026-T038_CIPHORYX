#ifndef dsa_module_h
#define dsa_module_h

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// 1. array structure for keeping static file records
typedef struct {
    char file_names[100][100];
    int count;
} file_array;

// 2. linked list node for dynamic file list management
typedef struct list_node {
    char file_name[100];
    struct list_node *next;
} list_node;

// 3. stack structure for recent user activities (lifo)
typedef struct {
    char logs[100][100];
    int top;
} activity_stack;

// 4. queue structure for handling file requests (fifo)
typedef struct {
    char requests[100][100];
    int front;
    int rear;
} request_queue;

// 5. hash table node for fast file lookup
typedef struct hash_node {
    char key[100];
    char path[200];
    struct hash_node *next;
} hash_node;

// 6. tree node for showing folder and file structure
typedef struct tree_node {
    char name[100];
    int is_folder;
    struct tree_node *first_child;
    struct tree_node *next_sibling;
} tree_node;

#endif