/**
 * TSX Sample Component
 * Tests TypeScript classes and React components with JSX
 */

import React from 'react';

// TypeScript interface for props
interface UserProps {
    name: string;
    email: string;
    age?: number;
}

interface ButtonProps {
    label: string;
    onClick: () => void;
    disabled?: boolean;
    variant?: 'primary' | 'secondary' | 'danger';
}

// TypeScript class (non-React)
class UserService {
    private users: Map<string, UserProps>;

    constructor() {
        this.users = new Map();
    }

    addUser(id: string, user: UserProps): void {
        this.users.set(id, user);
    }

    getUser(id: string): UserProps | undefined {
        return this.users.get(id);
    }

    getAllUsers(): UserProps[] {
        return Array.from(this.users.values());
    }

    removeUser(id: string): boolean {
        return this.users.delete(id);
    }
}

// Function component with TypeScript types
const UserCard: React.FC<UserProps> = ({ name, email, age }) => {
    return (
        <div className="user-card">
            <h2>{name}</h2>
            <p>Email: {email}</p>
            {age && <p>Age: {age}</p>}
        </div>
    );
};

// Function component with complex JSX
const Button: React.FC<ButtonProps> = ({
    label,
    onClick,
    disabled = false,
    variant = 'primary'
}) => {
    const getButtonClass = (): string => {
        return `btn btn-${variant} ${disabled ? 'btn-disabled' : ''}`;
    };

    return (
        <button
            className={getButtonClass()}
            onClick={onClick}
            disabled={disabled}
        >
            {label}
        </button>
    );
};

// Class component with TypeScript
interface CounterProps {
    initialCount?: number;
    step?: number;
}

interface CounterState {
    count: number;
    history: number[];
}

class Counter extends React.Component<CounterProps, CounterState> {
    private maxHistory: number = 10;

    constructor(props: CounterProps) {
        super(props);
        this.state = {
            count: props.initialCount || 0,
            history: [props.initialCount || 0]
        };
    }

    increment = (): void => {
        const step = this.props.step || 1;
        this.setState((prevState) => ({
            count: prevState.count + step,
            history: this.addToHistory(prevState.history, prevState.count + step)
        }));
    };

    decrement = (): void => {
        const step = this.props.step || 1;
        this.setState((prevState) => ({
            count: prevState.count - step,
            history: this.addToHistory(prevState.history, prevState.count - step)
        }));
    };

    reset = (): void => {
        const initialCount = this.props.initialCount || 0;
        this.setState({
            count: initialCount,
            history: [initialCount]
        });
    };

    private addToHistory(history: number[], value: number): number[] {
        const newHistory = [...history, value];
        if (newHistory.length > this.maxHistory) {
            return newHistory.slice(-this.maxHistory);
        }
        return newHistory;
    }

    render(): React.ReactNode {
        const { count, history } = this.state;

        return (
            <div className="counter">
                <h2>Counter: {count}</h2>
                <div className="controls">
                    <Button label="Decrement" onClick={this.decrement} />
                    <Button label="Reset" onClick={this.reset} variant="secondary" />
                    <Button label="Increment" onClick={this.increment} />
                </div>
                <div className="history">
                    <h3>History</h3>
                    <ul>
                        {history.map((value, index) => (
                            <li key={index}>{value}</li>
                        ))}
                    </ul>
                </div>
            </div>
        );
    }
}

// Generic TypeScript class
class Repository<T extends { id: string }> {
    private items: Map<string, T>;

    constructor() {
        this.items = new Map();
    }

    add(item: T): void {
        this.items.set(item.id, item);
    }

    get(id: string): T | undefined {
        return this.items.get(id);
    }

    getAll(): T[] {
        return Array.from(this.items.values());
    }

    remove(id: string): boolean {
        return this.items.delete(id);
    }

    filter(predicate: (item: T) => boolean): T[] {
        return this.getAll().filter(predicate);
    }
}

// Function component with hooks and TypeScript
const UserList: React.FC = () => {
    const [users, setUsers] = React.useState<UserProps[]>([]);
    const [loading, setLoading] = React.useState<boolean>(false);
    const [error, setError] = React.useState<string | null>(null);

    const fetchUsers = async (): Promise<void> => {
        setLoading(true);
        setError(null);
        try {
            // Simulate API call
            const response = await fetch('/api/users');
            const data: UserProps[] = await response.json();
            setUsers(data);
        } catch (err) {
            setError(err instanceof Error ? err.message : 'An error occurred');
        } finally {
            setLoading(false);
        }
    };

    React.useEffect(() => {
        fetchUsers();
    }, []);

    if (loading) {
        return <div>Loading...</div>;
    }

    if (error) {
        return (
            <div className="error">
                <p>Error: {error}</p>
                <Button label="Retry" onClick={fetchUsers} />
            </div>
        );
    }

    return (
        <div className="user-list">
            <h1>Users</h1>
            {users.length === 0 ? (
                <p>No users found</p>
            ) : (
                <div className="users">
                    {users.map((user, index) => (
                        <UserCard key={index} {...user} />
                    ))}
                </div>
            )}
            <Button label="Refresh" onClick={fetchUsers} />
        </div>
    );
};

// Complex component with nested JSX
interface TodoItem {
    id: string;
    text: string;
    completed: boolean;
}

interface TodoListProps {
    initialTodos?: TodoItem[];
}

const TodoList: React.FC<TodoListProps> = ({ initialTodos = [] }) => {
    const [todos, setTodos] = React.useState<TodoItem[]>(initialTodos);
    const [inputValue, setInputValue] = React.useState<string>('');

    const addTodo = (): void => {
        if (inputValue.trim()) {
            const newTodo: TodoItem = {
                id: Date.now().toString(),
                text: inputValue,
                completed: false
            };
            setTodos([...todos, newTodo]);
            setInputValue('');
        }
    };

    const toggleTodo = (id: string): void => {
        setTodos(todos.map(todo =>
            todo.id === id ? { ...todo, completed: !todo.completed } : todo
        ));
    };

    const removeTodo = (id: string): void => {
        setTodos(todos.filter(todo => todo.id !== id));
    };

    return (
        <div className="todo-list">
            <h1>Todo List</h1>
            <div className="input-section">
                <input
                    type="text"
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    onKeyPress={(e) => e.key === 'Enter' && addTodo()}
                    placeholder="Enter a new todo"
                />
                <Button label="Add" onClick={addTodo} />
            </div>
            <ul className="todos">
                {todos.map(todo => (
                    <li key={todo.id} className={todo.completed ? 'completed' : ''}>
                        <input
                            type="checkbox"
                            checked={todo.completed}
                            onChange={() => toggleTodo(todo.id)}
                        />
                        <span>{todo.text}</span>
                        <Button
                            label="Delete"
                            onClick={() => removeTodo(todo.id)}
                            variant="danger"
                        />
                    </li>
                ))}
            </ul>
            <div className="summary">
                <p>Total: {todos.length}</p>
                <p>Completed: {todos.filter(t => t.completed).length}</p>
                <p>Remaining: {todos.filter(t => !t.completed).length}</p>
            </div>
        </div>
    );
};

export { UserService, UserCard, Button, Counter, Repository, UserList, TodoList };
export type { UserProps, ButtonProps, CounterProps, CounterState, TodoItem, TodoListProps };
