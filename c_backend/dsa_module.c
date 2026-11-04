#include "dsa_module.h"

// --- 1. array operations ---
void init_array(file_array *arr) {
    arr->count = 0;
}

void add_to_array(file_array *arr, const char *name) {
    if (arr->count < 100) {
        strcpy(arr->file_names[arr->count], name);
        arr->count++;
    }
}

// --- 2. linked list operations ---
list_node* add_file_node(list_node *head, const char *name) {
    list_node *new_node = (list_node*)malloc(sizeof(list_node));
    strcpy(new_node->file_name, name);
    new_node->next = head;
    return new_node;
}

list_node* delete_file_node(list_node *head, const char *name) {
    list_node *temp = head;
    list_node *prev = NULL;

    while (temp != NULL && strcmp(temp->file_name, name) != 0) {
        prev = temp;
        temp = temp->next;
    }
    if (temp == NULL) return head;
    if (prev == NULL) head = temp->next;
    else prev->next = temp->next;

    free(temp);
    return head;
}

// --- 3. stack operations (recent activities) ---
void init_stack(activity_stack *stk) {
    stk->top = -1;
}

void push_activity(activity_stack *stk, const char *log_msg) {
    if (stk->top < 99) {
        stk->top++;
        strcpy(stk->logs[stk->top], log_msg);
    }
}

char* pop_activity(activity_stack *stk) {
    if (stk->top >= 0) {
        return stk->logs[stk->top--];
    }
    return "no_recent_activity";
}

// --- 4. queue operations (file requests) ---
void init_queue(request_queue *q) {
    q->front = 0;
    q->rear = 0;
}

void enqueue_request(request_queue *q, const char *req) {
    if (q->rear < 100) {
        strcpy(q->requests[q->rear], req);
        q->rear++;
    }
}

char* dequeue_request(request_queue *q) {
    if (q->front < q->rear) {
        return q->requests[q->front++];
    }
    return "queue_empty";
}

// --- 5. hashing operations (quick file search) ---
hash_node *hash_table[26] = {NULL};

int get_hash_index(const char *name) {
    char first_letter = name[0];
    if (first_letter >= 'a' && first_letter <= 'z') {
        return first_letter - 'a';
    }
    return 0;
}

void insert_hash(const char *name, const char *path) {
    int idx = get_hash_index(name);
    hash_node *new_node = (hash_node*)malloc(sizeof(hash_node));
    strcpy(new_node->key, name);
    strcpy(new_node->path, path);
    new_node->next = hash_table[idx];
    hash_table[idx] = new_node;
}

char* search_hash(const char *name) {
    int idx = get_hash_index(name);
    hash_node *temp = hash_table[idx];
    while (temp != NULL) {
        if (strcmp(temp->key, name) == 0) {
            return temp->path;
        }
        temp = temp->next;
    }
    return "not_found";
}

// --- 6. tree operations (folder hierarchy) ---
tree_node* create_tree_node(const char *name, int is_folder) {
    tree_node *node = (tree_node*)malloc(sizeof(tree_node));
    strcpy(node->name, name);
    node->is_folder = is_folder;
    node->first_child = NULL;
    node->next_sibling = NULL;
    return node;
}

void add_child_node(tree_node *parent, tree_node *child) {
    if (parent->first_child == NULL) {
        parent->first_child = child;
    } else {
        tree_node *temp = parent->first_child;
        while (temp->next_sibling != NULL) {
            temp = temp->next_sibling;
        }
        temp->next_sibling = child;
    }
}