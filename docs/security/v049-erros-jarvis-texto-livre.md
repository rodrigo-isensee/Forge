---
tipo: revisao-seguranca
contrato: 1
pedido: v049
branch: melhoria/v049-erros-jarvis-texto-livre
commit: 53e0cbeb7293116ae1946e66471ee650327fff09
parecer: aprovado
revisor: forge:security-engineer
data: 2026-12-08
---
# Review de segurança: v049 (ERROS-HISTORICO-LIDO-COMO-ERRO, PR 1348, E1.1099)

Escopo: `bin/forge_erros.py:26-27` (nova alternativa `(?<![-\w'"])ERRO-[A-Z]+: ` da `MARCA_DE_ERRO`), `tests/test_forge_erros.py:111-125`, `tests/mutantes/v049-erros-jarvis-texto-livre.json`, fragmento do changelog. Diff 9fb03eb3..53e0cbeb, revisão estática em cópia própria.

## Gatilhos
Gatilhos: controle do Forge (analisador de texto não confiável que alimenta o portão da retro de erros na promoção).

## Conclusão
- **Esconder erro da retro:** não abre caminho. A mudança só acrescenta uma alternativa (`|`) à regex; a anterior fica intacta, então toda linha que contava continua contando. Medido na pasta de controle (605 pedidos): chaves 336 → 344, nenhuma sai. As formas que seguem de fora (entre crases, colada a hífen, letra ou aspa, sem `: `) já ficavam de fora antes; não é regressão.
- **Travar o fechamento com linha forjada:** a superfície cresce só no sentido de falhar fechado (mais linhas exigem linha na retro); quem escreve no Histórico já podia forjar uma linha `ERRO-X:` no início do texto. As 8 chaves novas são todas anotações reais de erro do Jarvis (v0456, v046, v047, versao-037/038/041), sem falso positivo. A janela é presa ao `fim` da retro anterior (`bin/forge_erros.py`, `janela`), e as 9 retros existentes (0.48.6 a 0.49.4) dão o mesmo número de faltas com a regex velha e a nova: nenhuma versão fechada passa a acusar falta.
- **Custo:** a alternativa nova é linear (lookbehind de largura fixa, sem quantificador aninhado). Entradas patológicas no teto do histórico (8 MB: `ERRO-` repetido, `12:` repetido, `ERRO-A` repetido, texto comum) levam de 0,36 s a 0,50 s numa linha só; o teto de 1 MB por pedido (`TETO`) limita o caso real a ~0,07 s.
- **Regra afrouxada:** nenhuma. `tests/config.json` e `docs/regras/` fora do diff; a mudança endurece a contagem.
- Testes novos rodados um por vez na cópia: `test_erro_jarvis_com_dois_pontos_no_meio_do_texto_livre_conta` OK, `test_narracao_que_cita_erro_jarvis_sem_texto_depois_dos_dois_pontos_nao_conta` OK. Suíte inteira: CI do 53e0cbeb e do cf6f9c65 verde (run 48209018980, 48212041334).

## Achados

## Sondas

## Detalhe dos achados
Sem achado. Observação de projeto, sem caminho de ataque: narração que cita a marca seguida de `: texto` sem crase agora conta como erro e cobra linha na retro; falha fechada, contornada com crase como já documentado no comentário de `bin/forge_erros.py:24-25`.

## Riscos aceitos e ferramentas
Sem risco aceito. Ferramentas: leitura estática, sondas locais com a biblioteca padrão (regex velha × nova sobre a pasta de controle, faltas por retro, tempo em entrada de 8 MB). Nenhuma varredura externa; nada instalado.
