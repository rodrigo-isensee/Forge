---
tipo: revisao-seguranca
contrato: 1
pedido: v052
branch: melhoria/v052-fechar-le-o-commit-real
commit: 4101cdcd75475eaa1bc68251ba821147feccae0d
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-30
---
# Review de segurança: v052, o fechamento lê o commit como ele é (E900.1154, PR 2014)

**Veredito:** aprovado, sem achado no diff.

afrouxamento real: não. A mudança só tira da cópia local o poder de decidir se o passo 3b roda; nenhuma regra, guarda ou asserção de teste saiu.

Gatilhos: nenhum da lista da R-SEGURANCA (parecer pedido pelo brief).

- ci: 4101cdcd75475eaa1bc68251ba821147feccae0d verde

## Achados

## Sondas

## O que foi conferido
- **Esconder a lista:** fechado. `bin/forge-fechar:3309` lê a lista no commit da base sem seguir troca de objeto. O commit é o que o passo 2b comparou com o do servidor (`bin/forge-fechar:1915`). Os testes cobrem a troca do commit e a da árvore: nos dois casos o agregado roda e, reprovado, para o fechamento antes do merge.
- **Inventar a lista:** fechado. Com a lista só na cópia, o passo não roda. Isso não abre passagem: sem a lista no servidor, o `parecer agregar` já saía dormente com código 0 (`bin/forge-check`, `cmd_parecer_agregar`), e nada era recusado ali.
- **Mesma leitura nos dois lados:** o passo 3b passa a responder como o `bin/forge_pareceres.py`, que já não seguia a troca.
- **Mutante antigo:** em `tests/mutantes/v0481-f1p2-c3-4.json` só o trecho procurado acompanha a linha nova; a guarda e o teste são os mesmos.

As outras leituras do arquivo citadas pelo autor ficam fora deste diff e não bloqueiam; a triagem vai no relatório da etapa.

## CI e testes
No head revisado, as 10 partes da suíte, a instalação e as duas specs de mutação do diff estão verdes no CI; falta só o check que espera o parecer. Aqui rodou só `tests/test_fechar_le_o_commit_real.py`: 4 testes, verdes, em repositório descartável.

## Riscos aceitos e ferramentas
Nenhum risco aceito pedido. Ferramentas: leitura do código e o teste novo. Nenhuma sonda própria além dele.
