---
tipo: qa
contrato: 1
pedido: v052
branch: melhoria/v052-init-link-fora-do-modelo
commit: 7641a410b35d302b457e74b36b6968fd3de94550
parecer: aprovado
escopo: completo
bugs_criticos: 0
bugs_altos: 0
bugs_medios: 0
bugs_baixos: 0
data: 2026-12-25
---
# QA: v052, forge-init recusa link nos arquivos gravados fora do modelo (E900.121, PR 1750)

Aprovado. Nos usos comuns o `forge-init` instala igual à develop, a recusa diz o que fazer e seguir a instrução resolve.

afrouxamento real: não. Comparado com a develop, o diff do programa só acrescenta chamadas de recusa antes da primeira gravação; nenhuma recusa saiu nem mudou de alcance.

- ci: 7641a410b35d302b457e74b36b6968fd3de94550 verde

## Achados

## Critério → teste → resultado
| Critério | Teste | Fronteira protegida | Resultado |
|---|---|---|---|
| Projeto normal instala como antes | comparação base x head: pasta vazia com e sem git | quatro combinações de `--forcar` e `--sem-versionar` | passou |
| Projeto que já usa o Forge instala como antes | comparação base x head: instalado nos dois modos e anterior ao `.forge/` | arquivos já existentes | passou |
| Instalação sem versionar como antes | comparação base x head; `test_link_por_onde_nada_e_gravado_segue_aceito` | arquivo de ignorar não tocado nesse modo | passou |
| Arquivo de ignorar por link é recusado | `test_gitignore_por_link_e_recusado_antes_de_mudar` | alvo existente e pendurado | passou |
| Arquivo de versão por link é recusado | `test_versao_por_link_e_recusada_antes_de_mudar` | com e sem `--forcar`, projeto antigo | passou |
| Pasta de estado por link é recusada | `test_pasta_de_estado_por_link_e_recusada_antes_de_mudar` | pasta e pendurado | passou |
| Config por link é recusada sem versionar | `test_config_por_link_e_recusada_com_sem_versionar` | alvo existente e pendurado | passou |
| A mensagem diz o que fazer | sonda das quatro recusas | instrução seguida até instalar | passou |

## Cenários e resultado real
- **Comparação base x head** (`be2b8b38` x código de `7641a410`), em projeto de brinquedo: 20 comparações (vazio, sem git, já com o Forge, já com o Forge sem versionar, anterior ao `.forge/`; cada um nos quatro modos), 0 diferenças em código de saída, saída, erro, conteúdo e permissão dos arquivos, `core.hooksPath` e `info/exclude`. Nos dois casos sem git com `--sem-versionar`, os dois recusam igual (código 2).
- **Destino em subpasta de repositório** e **pasta do projeto alcançada por link**, com e sem `--sem-versionar`: iguais à base, código 0. A recusa não atinge a pasta do projeto, só o que está dentro dela.
- **Recusas** (arquivo de ignorar, versão, pasta de estado, config): código 2, projeto e alvo sem mudança, mensagem com o caminho do link e a instrução "Troque-o por um arquivo ou pasta comum e rode de novo. Nada foi mudado.". Trocado por arquivo ou pasta comum, a segunda rodada saiu com código 0.
- **Mais estrito que o necessário, e avisado no fragmento:** o arquivo de ignorar (fora do modo sem versionar) e o de versão por link são recusados mesmo quando nada seria gravado neles.
- **Link criado pelo próprio Forge:** busca em `bin`, `hooks`, `scripts`, `templates` e `.githooks` não achou ferramenta que ligue por link os quatro caminhos conferidos.

## Provas
- `python3 -m unittest tests.test_forge.ForgeInit`: 24 testes, OK.
- **Vermelho antes do verde**, `bin/forge-testes --vermelho be2b8b38 --modulos test_forge.ForgeInit`:

```
vermelho: base=be2b8b3827ec head=b86baaea1e3f módulos=test_forge.ForgeInit (restrito por --modulos)
revertidos à base: bin/forge-init, changelog.d/v052-init-link-fora-do-modelo.md, docs/reviews/v052-init-link-fora-do-modelo.md, docs/security/v052-init-link-fora-do-modelo.md
tests.test_forge.ForgeInit.test_config_por_link_e_recusada_com_sem_versionar · H=ok · B=falha · prova (asserção)
tests.test_forge.ForgeInit.test_gitignore_por_link_e_recusado_antes_de_mudar · H=ok · B=falha · prova (asserção)
tests.test_forge.ForgeInit.test_pasta_de_estado_por_link_e_recusada_antes_de_mudar · H=ok · B=falha · prova (asserção)
tests.test_forge.ForgeInit.test_versao_por_link_e_recusada_antes_de_mudar · H=ok · B=falha · prova (asserção)
contagem: não prova (passa na base)=20; prova (asserção)=4
```

  Os 20 que passam na base são testes de comportamento preservado.
- **Mutantes** (`tests/mutantes/v052-init-link-fora-do-modelo.json`): conferida a lista contra o diff, cada linha de guarda mudada tem mutante. A rodada é a do CI, por ordem do acionamento: a perna `mutação (specs do diff)` dessa spec está verde em `7641a410`. Não rodada aqui.
- **CI:** check-runs de `7641a410` concluídos com sucesso ou pulados por desenho, dez partes da suíte inclusive.
- **Não cumprido, por ordem:** `forge-check pr v052 --previo`.
