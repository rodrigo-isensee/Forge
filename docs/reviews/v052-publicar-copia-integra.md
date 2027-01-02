---
tipo: review
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-copia-integra
commit: 4611ef82cb61b0dc294c5403b89da7d05823f9db
parecer: aprovado
revisor: forge:tech-lead
data: 2027-01-02
---
# Review: v052, conferência da cópia antes de publicar a aprovação (PR 2102, E900.1820)

- ci: 4611ef82cb61b0dc294c5403b89da7d05823f9db verde

Diff lido: `c354a155ea09ec18eeeac0bdd1fd8d2c50d20e7e..4611ef82cb61b0dc294c5403b89da7d05823f9db` (E900.1817 e E900.1826): `bin/forge_pareceres.py`, o teste novo, a spec de mutação e o fragmento.

## Achados
- A1 (recomendado) bin/forge_pareceres.py:19 · o comentário e o fragmento dizem uns 10 s; numa cópia nova do Forge medi 24,5 s e, logo depois, 13,8 s, com a máquina ocupada. Trocar por "de 10 a 25 s", para a espera não parecer travamento
- A2 (recomendado) docs/adr/0019-parecer-como-status.md:30 · a lista do que o `publicar` confere não cita a conferência da cópia, nem a receita `envio-de-parecer.md` (passo 2) avisa da espera de até 120 s. Acrescentar uma frase em cada

## Parecer
**Aprovado.** O diff faz o que o item pede, num comportamento só, com 13 linhas novas de código. Os dois achados são de texto e não devolvem.

afrouxamento real: não. A mudança só acrescenta uma recusa. O `git_lido` sem `prazo` segue com os 30 s, e nenhuma recusa, regra ou teste existente saiu.

### Perguntas do brief
**A conferência vem depois das recusas rápidas e antes de qualquer gravação?** Sim. Antes dela ficam o contrato, a autoria, o PR aberto, a conta da sessão e a troca de veredito. Depois dela ficam o comentário, o registro local e os status. Antes dela, a cópia pode só receber objetos e a referência da develop, por busca do git que já existia para ler a base e o head; isso não publica nada. A recusa termina em "já gravado: nada", e o teste confere que nenhum POST saiu.

**O prazo de 120 s vale só para ela?** Sim. É a única chamada que passa `prazo`, e um teste confere que nenhuma outra leitura recebe 120 s.

**A mensagem de recusa diz o que fazer?** Sim: rodar o comando na cópia; se ele sair com 0, publicar de novo; se acusar erro, criar outra cópia, refazer a revisão nela e publicar de lá.

**A asserção do mutante que morria por erro no teste precisa mudar?** Não mais: o autor já a mudou neste head. Com a conferência cobrada também do parecer que reprova (`bin/forge_pareceres.py:787`), a recusa cai no `except` do teste e vira `self.fail`, que é falha de asserção (`tests/test_publicar_copia_integra.py:95`). Conferido por leitura; o job de mutação do CI dá os quatro mutantes declarados como mortos, mas não diz se foi por asserção ou por erro. Nos outros três, a morte também é por asserção: `assertRaisesRegex` sem a recusa esperada e `assertEqual` do prazo.

### Conferido
| Caso, em repositório descartável | Resultado |
|---|---|
| cópia íntegra, cópia rasa, cópia com base de objetos e commit desfeito | passa |
| cópia que não confere, também pela base de objetos e com outra configuração local | recusa |
| cópia real desta revisão | passa |

- CI do head: terminado e verde, com as 10 partes da suíte, a instalação, a mutação da spec do diff e a conferência da catraca.
- Não rodei suíte nem mutação nesta máquina, por ordem do brief.
