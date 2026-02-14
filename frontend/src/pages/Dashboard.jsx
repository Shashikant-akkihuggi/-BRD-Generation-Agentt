import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Plus, FolderOpen, Calendar, Trash2 } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import { projectsAPI } from '../services/api';
import Navbar from '../components/Navbar';
import GlassCard from '../components/GlassCard';
import AnimatedButton from '../components/AnimatedButton';
import LoadingSpinner from '../components/LoadingSpinner';

export default function Dashboard() {
    const navigate = useNavigate();
    const [projects, setProjects] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showModal, setShowModal] = useState(false);
    const [newProject, setNewProject] = useState({
        name: '',
        description: '',
        keywords: '',
    });

    useEffect(() => {
        loadProjects();
    }, []);

    const loadProjects = async () => {
        try {
            const response = await projectsAPI.list();
            setProjects(response.data);
        } catch (error) {
            console.error('Error loading projects:', error);
        } finally {
            setLoading(false);
        }
    };

    const handleCreateProject = async (e) => {
        e.preventDefault();
        try {
            const keywords = newProject.keywords.split(',').map(k => k.trim()).filter(k => k);
            await projectsAPI.create({
                ...newProject,
                keywords: keywords.length > 0 ? keywords : null,
            });
            toast.success('Project created successfully!');
            setShowModal(false);
            setNewProject({ name: '', description: '', keywords: '' });
            loadProjects();
        } catch (error) {
            console.error('Error creating project:', error);
        }
    };

    const handleDeleteProject = async (id) => {
        if (!confirm('Are you sure you want to delete this project?')) return;

        try {
            await projectsAPI.delete(id);
            toast.success('Project deleted successfully!');
            loadProjects();
        } catch (error) {
            console.error('Error deleting project:', error);
        }
    };

    return (
        <div className="min-h-screen animated-bg">
            <div className="blob blob-1" />
            <div className="blob blob-2" />
            <div className="blob blob-3" />

            <Navbar />

            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 relative z-10">
                <motion.div
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="flex justify-between items-center mb-8"
                >
                    <div>
                        <h1 className="text-4xl font-bold text-gradient mb-2">Projects</h1>
                        <p className="text-gray-400">Manage your BRD projects</p>
                    </div>

                    <AnimatedButton onClick={() => setShowModal(true)}>
                        <Plus className="w-5 h-5 inline mr-2" />
                        New Project
                    </AnimatedButton>
                </motion.div>

                {loading ? (
                    <div className="flex justify-center items-center h-64">
                        <LoadingSpinner size="lg" />
                    </div>
                ) : projects.length === 0 ? (
                    <motion.div
                        initial={{ opacity: 0, scale: 0.9 }}
                        animate={{ opacity: 1, scale: 1 }}
                        className="text-center py-20"
                    >
                        <FolderOpen className="w-20 h-20 text-gray-600 mx-auto mb-4" />
                        <h3 className="text-2xl font-semibold text-gray-400 mb-2">No projects yet</h3>
                        <p className="text-gray-500 mb-6">Create your first project to get started</p>
                        <AnimatedButton onClick={() => setShowModal(true)}>
                            <Plus className="w-5 h-5 inline mr-2" />
                            Create Project
                        </AnimatedButton>
                    </motion.div>
                ) : (
                    <motion.div
                        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
                        initial="hidden"
                        animate="visible"
                        variants={{
                            visible: {
                                transition: {
                                    staggerChildren: 0.1,
                                },
                            },
                        }}
                    >
                        {projects.map((project) => (
                            <motion.div
                                key={project.id}
                                variants={{
                                    hidden: { opacity: 0, y: 20 },
                                    visible: { opacity: 1, y: 0 },
                                }}
                            >
                                <GlassCard
                                    className="cursor-pointer group relative"
                                    onClick={() => navigate(`/project/${project.id}`)}
                                >
                                    <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity">
                                        <motion.button
                                            whileHover={{ scale: 1.1 }}
                                            whileTap={{ scale: 0.9 }}
                                            onClick={(e) => {
                                                e.stopPropagation();
                                                handleDeleteProject(project.id);
                                            }}
                                            className="p-2 bg-red-500/20 rounded-lg hover:bg-red-500/30 transition-colors"
                                        >
                                            <Trash2 className="w-4 h-4 text-red-400" />
                                        </motion.button>
                                    </div>

                                    <h3 className="text-xl font-semibold mb-2 text-white group-hover:text-primary-400 transition-colors">
                                        {project.name}
                                    </h3>
                                    <p className="text-gray-400 text-sm mb-4 line-clamp-2">
                                        {project.description || 'No description'}
                                    </p>

                                    {project.keywords && project.keywords.length > 0 && (
                                        <div className="flex flex-wrap gap-2 mb-4">
                                            {project.keywords.slice(0, 3).map((keyword, idx) => (
                                                <span
                                                    key={idx}
                                                    className="px-3 py-1 bg-primary-500/20 text-primary-300 rounded-full text-xs"
                                                >
                                                    {keyword}
                                                </span>
                                            ))}
                                            {project.keywords.length > 3 && (
                                                <span className="px-3 py-1 bg-gray-500/20 text-gray-400 rounded-full text-xs">
                                                    +{project.keywords.length - 3}
                                                </span>
                                            )}
                                        </div>
                                    )}

                                    <div className="flex items-center text-xs text-gray-500">
                                        <Calendar className="w-3 h-3 mr-1" />
                                        {new Date(project.created_at).toLocaleDateString()}
                                    </div>
                                </GlassCard>
                            </motion.div>
                        ))}
                    </motion.div>
                )}
            </div>

            {/* Create Project Modal */}
            {showModal && (
                <motion.div
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="fixed inset-0 bg-transparent backdrop-blur-sm flex items-center justify-center p-4 z-50"
                    onClick={() => setShowModal(false)}
                >
                    <motion.div
                        initial={{ scale: 0.9, opacity: 0 }}
                        animate={{ scale: 1, opacity: 1 }}
                        exit={{ scale: 0.9, opacity: 0 }}
                        onClick={(e) => e.stopPropagation()}
                        className="w-full max-w-md"
                    >
                        <GlassCard hover={false}>
                            <h2 className="text-2xl font-bold mb-6 text-gradient">Create New Project</h2>

                            <form onSubmit={handleCreateProject} className="space-y-4">
                                <div>
                                    <label className="block text-sm font-medium text-gray-300 mb-2">
                                        Project Name *
                                    </label>
                                    <input
                                        type="text"
                                        required
                                        value={newProject.name}
                                        onChange={(e) => setNewProject({ ...newProject, name: e.target.value })}
                                        className="w-full px-4 py-3 glass rounded-xl focus:glow-border outline-none transition-all"
                                        placeholder="My Awesome Project"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-gray-300 mb-2">
                                        Description
                                    </label>
                                    <textarea
                                        value={newProject.description}
                                        onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
                                        className="w-full px-4 py-3 glass rounded-xl focus:glow-border outline-none transition-all resize-none"
                                        rows="3"
                                        placeholder="Brief description of your project"
                                    />
                                </div>

                                <div>
                                    <label className="block text-sm font-medium text-gray-300 mb-2">
                                        Keywords (comma-separated)
                                    </label>
                                    <input
                                        type="text"
                                        value={newProject.keywords}
                                        onChange={(e) => setNewProject({ ...newProject, keywords: e.target.value })}
                                        className="w-full px-4 py-3 glass rounded-xl focus:glow-border outline-none transition-all"
                                        placeholder="authentication, payment, dashboard"
                                    />
                                </div>

                                <div className="flex space-x-3 pt-4">
                                    <AnimatedButton type="submit" className="flex-1">
                                        Create Project
                                    </AnimatedButton>
                                    <AnimatedButton
                                        type="button"
                                        variant="secondary"
                                        onClick={() => setShowModal(false)}
                                        className="flex-1"
                                    >
                                        Cancel
                                    </AnimatedButton>
                                </div>
                            </form>
                        </GlassCard>
                    </motion.div>
                </motion.div>
            )}
        </div>
    );
}
