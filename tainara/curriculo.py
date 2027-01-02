from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
az=HexColor('#1b3048')
T=ParagraphStyle('t',fontName='Helvetica-Bold',fontSize=20,leading=24,textColor=az)
S=ParagraphStyle('s',fontName='Helvetica',fontSize=11,leading=15)
H=ParagraphStyle('h',fontName='Helvetica-Bold',fontSize=11.5,leading=14,textColor=az,spaceBefore=10,spaceAfter=4)
P=ParagraphStyle('p',fontName='Helvetica',fontSize=10,leading=13.5,spaceAfter=4)
B=ParagraphStyle('b',parent=P,fontName='Helvetica-Bold',spaceAfter=1,spaceBefore=3)
st=[Paragraph('Tainara Faustino',T),Paragraph('Atendimento ao Cliente | Vendas | Redes Sociais | Secretariado',S),
 Paragraph('Cacoal/RO | (17) 99663-3058 | faustinotainara5@gmail.com',P),
 Paragraph('OBJETIVO',H),Paragraph('Vaga em atendimento ao cliente, teleatendimento, suporte, vendas, pré-vendas, redes sociais, secretariado ou apoio administrativo, em home office ou presencial em Cacoal/RO.',P),
 Paragraph('RESUMO PROFISSIONAL',H),Paragraph('Experiência em atendimento presencial e digital (WhatsApp, Instagram e Facebook), vendas no varejo e secretariado de clínica odontológica. Boa comunicação, facilidade de relacionamento, acolhimento ao cliente e foco em resolver solicitações. Computador e celular disponíveis para home office e disponibilidade para atendimento por ligações.',P),
 Paragraph('EXPERIÊNCIA PROFISSIONAL',H)]
for a,b in [('Secretária | Clínica Odontológica Lessane Lozano (4 meses)','Recepção e atendimento por canais digitais, organização de documentos e conversão de contatos online em pacientes para tratamento com prótese protocolo fixa.'),
 ('Redes Sociais e Atendimento | Nova Fórmula (1 ano)','Atendimento presencial e via WhatsApp, Instagram e Facebook, organização dos canais digitais e criação de conteúdo para divulgar ofertas.'),
 ('Redes Sociais e Atendimento | Rondolimp Produtos de Limpeza (6 meses)','Atendimento ao cliente na loja e pelas redes sociais, produção de anúncios e vídeos de produtos.'),
 ('Vendedora | Tom Brasil (1 ano e 3 meses)','Vendas, atendimento ao cliente, acompanhamento de estoque e organização do espaço de vendas.'),
 ('Vendedora | Selaria Anastácio (1 ano)','Vendas no varejo, atendimento ao público e participação no controle de estoque.')]:
    st+=[Paragraph(a,B),Paragraph(b,P)]
st+=[Paragraph('COMPETÊNCIAS',H),Paragraph('Atendimento ao cliente, atendimento por telefone, atendimento via WhatsApp e redes sociais, comunicação escrita e verbal, relacionamento com clientes, vendas, conversão de contatos, marketing digital, criação de conteúdo, organização de documentos, rotinas administrativas, controle de estoque.',P),
 Paragraph('FORMAÇÃO E CURSOS',H)]
for c in ['Ensino médio completo | EMEF Ruth Dalva Ferraz Farão','Administração | Senac','Administração de Recursos Humanos | Portal Ideia','Administração de Vendas | Portal Ideia','Aperfeiçoamento em Marketing Digital | Portal Ideia']:
    st.append(Paragraph(c,P))
SimpleDocTemplate('Tainara_Faustino_Curriculo.pdf',pagesize=A4,leftMargin=50,rightMargin=50,topMargin=40,bottomMargin=40,title='Currículo Tainara Faustino',author='Tainara Faustino').build(st)
