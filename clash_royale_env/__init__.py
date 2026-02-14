from .envs.core import ClashCoreEnv

try:
    from gymnasium.envs.registration import register
    register(
        id='ClashRoyale-v0',
        entry_point='clash_royale_env.envs.gym_env:ClashRoyaleEnv',
        max_episode_steps=3600, # 3 mins
    )
except ImportError:
    pass
