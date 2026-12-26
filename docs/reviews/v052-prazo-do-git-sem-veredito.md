---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-prazo-do-git-sem-veredito
commit: efa946e419b063b543ef4eb4d144cd0fe6483e2e
parecer: aprovado
revisor: forge:tech-lead
data: 2026-12-25
---
# Review: v052, E900.393 (PR 1788)

- ci: efa946e419b063b543ef4eb4d144cd0fe6483e2e verde

## Achados
- A2 (recomendado) bin/forge-testes:1337 · o teste `isinstance(erro.__context__, subprocess.TimeoutExpired)` está repetido no `bin/forge-mutante:1117` e depende do contexto de um erro levantado com `from None` em outro módulo; um erro próprio do prazo no `forge_apoio_testes.py` diria isso num lugar só.

## Parecer
Aprovado. O A1, único bloqueante, está fechado, e o teste novo prova por que o mutante vivia numa rodada e morria na outra.

**Delta lido:** `dc15652d391ee5324bc8753b4dce6620fc775551..efa946e419b063b543ef4eb4d144cd0fe6483e2e`. Fora dos pareceres, só mudam `tests/test_prazo_do_git_sem_veredito.py` e `tests/test_testes_tocados.py`. O código das duas ferramentas é o que o parecer anterior já deu como certo, e essa parte segue valendo sem ser refeita. O A2 vem de lá, continua recomendado e não impede o merge.

**O A1 está fechado?** Sim. O nome do módulo novo entrou na lista esperada, sem tirar nenhum outro. O teste passa na cópia do revisor, e a parte 1/10 da suíte, que estava vermelha, está verde.

**O teste novo prova a causa?** Sim. O Python reaproveita o arquivo compilado quando o tamanho e o segundo de gravação do fonte são os mesmos. O mutante que troca a saída 2 por 1 (`bin/forge-mutante:2060`) tem o mesmo tamanho do original; gravado no mesmo segundo, o teste rodava o original compilado, e não o mutante. Conferi numa cópia de rascunho:

| Carga da ferramenta no teste | O que rodou | Resultado |
|---|---|---|
| antiga | o teste novo, `test_compilado_velho_de_mesmo_tamanho_e_mtime_nao_vale` | falha por asserção (2 no lugar de 1) |
| antiga | o mutante, com tamanho e segundo iguais aos do original | o teste passa: mutante vivo |
| nova | o mesmo mutante, com o mesmo compilado velho na pasta | o teste falha: mutante morto |

O teste novo fixa o horário do arquivo e confere antes que o compilado existe, então não depende da sorte do relógio. A carga nova compila sempre a partir do texto, o que resolve a causa em vez de repetir a rodada.

**Alguma asserção saiu?** Não. O delta não remove teste nem asserção: acrescenta um teste, com duas asserções, e um nome à lista. O arquivo de mutantes declarados não mudou.

**Afrouxamento real: não.** Em relação à develop, nenhum teste, regra ou recusa saiu. O delta deixa a prova por mutação mais firme.

**CI.** Lido com a rodada do commit revisado terminada: as dez partes da suíte, a mutação da spec do pedido, a instalação, as verificações longas e a catraca estão verdes. A mutação não rodou na máquina do autor, por carga; quem a prova é esse check do CI. Na cópia do revisor, o módulo novo e o teste do A1 passam (10 testes).
