---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-ataques-vigia-na-develop
commit: 8accac8651484fd63cccd5c0b92d40d7666a13ec
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-22
---
# Review de segurança: v049, ataques ao vigia na develop (E1.3380, PR 1662)

Pergunta do brief: publicar este texto entrega caminho de ataque ou segredo? Não. São 2 arquivos novos e 87 linhas de documento; nenhum código, teste, workflow ou configuração muda.

## Gatilhos
Gatilhos: nenhum (o parecer foi pedido pelo brief, por causa do conteúdo publicado)

## O que foi conferido
- **"Fora destes testes", escopo do token** (`docs/security/vigia-ataques-0312.md:84`): a develop já publica o mesmo limite, com mais detalhe (de quem é o token e a lista de escopos), em `docs/propostas/g4-trava-real-bp8.md:11` e `:12`. A linha nova não cita conta, escopo nem valor.
- **"Fora destes testes", status forjado por quem já tem escrita** (`docs/security/vigia-ataques-0312.md:85`): a develop já publica o limite e a defesa em `docs/adr/0019-parecer-como-status.md:78`, `:109` (conta dona, M1.4; registro local, M4.1) e `:146`, e em `docs/propostas/g4-trava-real-bp8.md:47`. O ator já precisa ter escrita no repositório: o texto não dá capacidade a quem é de fora.
- **Os 20 ataques (A1 a D3):** cada um vem com defesa e teste. O código do vigia e os testes já são públicos na develop, então o texto não revela brecha aberta. Li `bin/forge-vigia` contra a lista: escrita única com `--undo` fixo e número inteiro (B1, B6), filtro de fork e de base (A6, B2), releitura antes de escrever (D1, D2), saída em forma fechada (B5), teto e prazo (C2, C3).
- **Item C1 defasado:** o texto diz que nenhum workflow reage a `ready_for_review`; hoje `.github/workflows/catraca.yml:8` reage. Não abre ataque: `test_c1_excecao_ready_for_review_so_na_catraca_leve` limita a exceção, e o corpo do PR a declara.
- **Segredo e dado pessoal:** busca por padrão no documento (URL, e-mail ou menção, caminho de máquina, sha de 40, prefixo de token, IP, caractere de controle ou bidirecional) sem nenhuma ocorrência.

## Achados

## Sondas

## Riscos aceitos e ferramentas
Nenhum risco aceito. Rodei só `tests/test_forge_vigia.py` (35 testes, OK); a suíte inteira é a do CI. O varredor de segredos da skill não está no PATH desta estação: lacuna coberta aqui pela busca por padrão e pela leitura das 87 linhas.

- ci: 8accac8651484fd63cccd5c0b92d40d7666a13ec verde
