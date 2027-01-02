---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-publicar-sem-objeto-trocado
commit: 1f8d3d4aced987dc3edbad7dbff0ba4a785fb555
parecer: aprovado
revisor: forge:security-engineer
data: 2027-01-02
---
# Review de segurança: v052, a aprovação não sai de cópia com histórico trocado (PR 2120, E900.1959)

**Aprovado.** A aprovação passa a recusar a cópia com objeto substituto ou enxerto do git, e também a que não dá para ler. Nenhum achado no diff.

- afrouxamento real: não. Nenhuma recusa sai; entra uma, antes da conferência de integridade que já existia. O rótulo é pedido só porque `bin/forge_pareceres.py` é protegido.
- CI do `commit:`: verde, com as dez partes da suíte, a instalação e a mutação do diff. Pendentes só os dois checks que esperam o parecer e o rótulo.
- Mutantes: os seis de `tests/mutantes/v052-publicar-sem-objeto-trocado.json` morreram, pelo registro do CI.

## Gatilhos
Gatilhos: controle do Forge (`bin/forge_pareceres.py`, a publicação do parecer).

## Achados

## Sondas

## Detalhe dos achados
**Objeto substituto e enxerto** (`bin/forge_pareceres.py:759`). Recusaram: substituto solto, empacotado e no outro formato de referências do git, na worktree ligada, numa subpasta e por caminho relativo; enxerto comum, vazio e como link sem alvo. Opções da config da cópia e do usuário que escondem ou desligam a troca não mudaram a resposta.

**Variáveis do git** (`bin/forge_pareceres.py:757`). As duas que ligam a troca recusam só por existir, mesmo vazias. Com outras onze no ambiente, uma por vez, entre elas as que apontam para outro repositório, a cópia trocada seguiu recusada e a limpa seguiu aceita: a cópia lida é sempre a da publicação.

**Leitura que falha.** Recusa com o git que sai com erro, com pasta que não é repositório e sem `/proc`. Se o `forge-copia` vizinho falta, sai a recusa com o motivo (`bin/forge_pareceres.py:755`); se está quebrado, é antigo ou perdeu uma dependência, o comando para com erro antes de gravar. Nos dois casos nada é aprovado.

**Carga do `forge-copia`** (`bin/forge_pareceres.py:751`). O caminho sai da pasta do próprio módulo, com os links resolvidos, e não da pasta corrente nem da cópia. Com arquivos de mesmo nome plantados na cópia revisada, e a conferência rodada de dentro dela, nenhum foi executado. A carga só define funções e constantes: o corpo principal não roda. A confiança é a que o comando já tinha nos módulos ao lado dele.

**Cópia legítima.** Passaram a cópia limpa, a worktree limpa, a pasta de trocas vazia, o índice de commits gravado e a cópia criada pelo `forge-copia clone`, com e sem a base de objetos.

**Parecer que reprova.** Segue sem esperar a conferência (`bin/forge_pareceres.py:807`), como o desenho pede: reprovar nunca é barrado pelo estado da cópia.

## Limite conhecido
A conferência vale para o estado da cópia na hora de publicar e para as formas de troca que o pedido nomeia. O que fica fora delas já era assim antes deste PR, não piora aqui e foi ao relatório da etapa.

## Riscos aceitos e ferramentas
Nenhum risco aceito novo. Leitura do código, `tests.test_publicar_copia_integra` (18 testes verdes aqui) e sondas com a função de verdade, só em repositórios temporários; nenhuma publicou. As varreduras de segredo e de análise estática não foram rodadas nesta etapa: lacuna; o diff não toca workflow nem dependência.
