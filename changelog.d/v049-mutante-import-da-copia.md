### Corrigido
- forge-mutante: o teste que importa por nome um módulo de bin/ lê o da cópia com a mutação, nunca o do repositório de onde a ferramenta roda. Antes, um mutante podia sair como "sobreviveu" porque o teste leu o código sem a troca; agora, sem a pasta da cópia no caminho, o import falha à vista (MUTANTE-DEFEITOS-TRIADOS, v049 E1.4244)
